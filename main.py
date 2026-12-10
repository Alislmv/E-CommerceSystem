import argparse
from getpass import getpass
from html import escape
from pathlib import Path

from exceptions.customExceptions import ECommerceError
from repositories.jsonRepo import JsonRepo
from services.authService import AuthService
from services.cartService import CartService
from services.categoryService import CategoryService
from services.orderService import OrderService
from services.productService import ProductService
from services.userService import UserService
from utils.validators import validateOrderStatus


ROOT = Path(__file__).resolve().parent
DATABASE = ROOT / "database"


class ECommerceApplication:
    def __init__(self):
        self.userRepository = JsonRepo(DATABASE / "users.json")
        self.productRepository = JsonRepo(DATABASE / "products.json")
        self.categoryRepository = JsonRepo(DATABASE / "categories.json")
        self.orderRepository = JsonRepo(DATABASE / "orders.json")
        self.cartRepository = JsonRepo(
            DATABASE / "carts.json",
            idField="customer_id",
        )

        self.authService = AuthService(self.userRepository)
        self.productService = ProductService(
            self.productRepository,
            self.categoryRepository,
        )
        self.categoryService = CategoryService(
            self.categoryRepository,
            self.productRepository,
        )
        self.cartService = CartService(
            self.cartRepository,
            self.productRepository,
        )
        self.orderService = OrderService(
            self.orderRepository,
            self.productRepository,
            self.cartService,
        )
        self.userService = UserService(
            self.userRepository,
            self.orderRepository,
        )

    def start(self):
        self.mainMenu()

    def runWeb(self):
        import gradio as gr

        def categoryChoices(categories):
            return [(item.name, item.id) for item in categories]

        def productChoices(products):
            return [(f"{item.name} — {item.price:.2f} AZN", item.id) for item in products]

        def productCards(actor, products):
            if not products:
                return '<div class="empty">The catalog is empty. Check back later.</div>'
            categories = {
                item.id: item.name
                for item in self.categoryService.listCategories(actor)
            }
            cards = []
            for item in products:
                cards.append(
                    '<article class="card">'
                    f'<small>{escape(categories.get(item.categoryId, "General"))}</small>'
                    f'<h3>{escape(item.name)}</h3><p>{escape(item.description)}</p>'
                    f'<strong>{item.price:.2f} AZN</strong>'
                    f'<span>{item.stock} in stock</span></article>'
                )
            return '<div class="products">' + ''.join(cards) + '</div>'

        def cartText(cart):
            if not cart.items:
                return 'Your cart is empty.'
            lines = [
                f"{item.name} × {item.quantity} — {item.subtotal:.2f} AZN"
                for item in cart.items
            ]
            return '\n'.join(lines) + f"\n\nTotal: {cart.calculateTotal():.2f} AZN"

        def authenticate(email, password, role):
            try:
                actor = self.authService.login(email, password)
                if actor.role != role:
                    return None, 'This account does not have the selected role.'
                return actor.id, f'Welcome, {actor.name}.'
            except (ECommerceError, ValueError, TypeError, OSError) as error:
                return None, f'Sign-in failed: {error}'

        def customerSignIn(email, password):
            userId, message = authenticate(email, password, 'customer')
            if userId is None:
                return None, message, gr.update(visible=True), gr.update(visible=False), '', gr.update(choices=[]), ''
            try:
                actor = self._webActor(userId, 'customer')
                products = self.productService.listProducts(actor)
                cart = self.cartService.getCart(actor)
                return (
                    userId, message, gr.update(visible=False), gr.update(visible=True),
                    productCards(actor, products), gr.update(choices=productChoices(products)),
                    cartText(cart),
                )
            except (ECommerceError, ValueError, TypeError, OSError) as error:
                return None, f'Could not load account: {error}', gr.update(visible=True), gr.update(visible=False), '', gr.update(choices=[]), ''

        def adminSignIn(email, password):
            userId, message = authenticate(email, password, 'admin')
            if userId is None:
                return (
                    None, message, gr.update(visible=True), gr.update(visible=False),
                    gr.update(choices=[]), '', '', '', '', [], '',
                )
            try:
                actor = self._webActor(userId, 'admin')
                categories = self.categoryService.listCategories(actor)
                products = self.productService.listProducts(actor)
                customers = self.userService.listCustomers(actor)
                return (
                    userId, message, gr.update(visible=False), gr.update(visible=True),
                    gr.update(choices=categoryChoices(categories)), productCards(actor, products),
                    gr.update(value=actor.name), gr.update(value=actor.surname),
                    gr.update(value=actor.email), customerRows(customers),
                    f'{len(customers)} customer(s) loaded.',
                )
            except (ECommerceError, ValueError, TypeError, OSError) as error:
                return (
                    None, f'Could not load dashboard: {error}',
                    gr.update(visible=True), gr.update(visible=False),
                    gr.update(choices=[]), '', '', '', '', [], '',
                )

        def customerRows(customers):
            return [
                [
                    customer.id,
                    customer.name,
                    customer.surname,
                    customer.email,
                    'Blocked' if customer.isBlocked else 'Active',
                    customer.createdAt,
                ]
                for customer in customers
            ]

        def refreshCustomers(userId):
            try:
                admin = self._webActor(userId, 'admin')
                customers = self.userService.listCustomers(admin)
                return customerRows(customers), f'{len(customers)} customer(s) loaded.'
            except (ECommerceError, ValueError, TypeError, OSError) as error:
                return [], f'Could not load customers: {error}'

        def saveAdminProfile(userId, name, surname, email):
            try:
                admin = self._webActor(userId, 'admin')
                updated = self.userService.updateAdminProfile(
                    admin,
                    name,
                    surname,
                    email,
                )
                return (
                    f'Profile updated for {updated.email}.',
                    gr.update(value=updated.name),
                    gr.update(value=updated.surname),
                    gr.update(value=updated.email),
                )
            except (ECommerceError, ValueError, TypeError, OSError) as error:
                return f'Could not update profile: {error}', gr.update(), gr.update(), gr.update()

        def updateAdminPassword(userId, currentPassword, newPassword, confirmation):
            try:
                admin = self._webActor(userId, 'admin')
                updated = self.authService.changePassword(
                    admin,
                    currentPassword,
                    newPassword,
                    confirmation,
                )
                return (
                    f'Password updated for {updated.email}.',
                    gr.update(value=''),
                    gr.update(value=''),
                    gr.update(value=''),
                )
            except (ECommerceError, ValueError, TypeError, OSError) as error:
                return f'Could not update password: {error}', gr.update(), gr.update(), gr.update()

        def registerCustomer(name, surname, email, password, confirmation):
            try:
                customer = self.authService.register(name, surname, email, password, confirmation)
                return f'Account created for {customer.email}. You can now sign in.'
            except (ECommerceError, ValueError, TypeError, OSError) as error:
                return f'Registration failed: {error}'

        def registerAdmin(name, surname, email, password, confirmation):
            try:
                admin = self.authService.registerAdmin(
                    name,
                    surname,
                    email,
                    password,
                    confirmation,
                )
                return f'Administrator account created for {admin.email}.'
            except (ECommerceError, ValueError, TypeError, OSError) as error:
                return f'Could not create administrator: {error}'

        def refreshProducts(userId, query):
            try:
                actor = self._webActor(userId, 'customer')
                products = (
                    self.productService.searchProducts(actor, query)
                    if query and query.strip()
                    else self.productService.listProducts(actor)
                )
                return productCards(actor, products), gr.update(choices=productChoices(products), value=None), f'{len(products)} product(s).'
            except (ECommerceError, ValueError, TypeError, OSError) as error:
                return f'Could not load products: {escape(str(error))}', gr.update(choices=[]), f'Search failed: {error}'

        def addToCart(userId, productId, quantity):
            try:
                actor = self._webActor(userId, 'customer')
                if quantity is None or int(quantity) != quantity:
                    raise ValueError('Quantity must be a whole number.')
                cart = self.cartService.addToCart(actor, productId, int(quantity))
                return 'Added to cart.', cartText(cart)
            except (ECommerceError, ValueError, TypeError, OSError) as error:
                return f'Could not add product: {error}', gr.update()

        def checkout(userId, address):
            try:
                actor = self._webActor(userId, 'customer')
                order = self.orderService.checkout(actor, address)
                return f'Order placed: {order.id}', cartText(self.cartService.getCart(actor))
            except (ECommerceError, ValueError, TypeError, OSError) as error:
                return f'Checkout failed: {error}', gr.update()

        def addCategory(userId, name, description):
            try:
                actor = self._webActor(userId, 'admin')
                category = self.categoryService.addCategory(actor, name, description)
                categories = self.categoryService.listCategories(actor)
                return 'Category added.', gr.update(
                    choices=categoryChoices(categories),
                    value=category.id,
                )
            except (ECommerceError, ValueError, TypeError, OSError) as error:
                return f'Could not add category: {error}', gr.update()

        def addProduct(userId, name, description, price, stock, categoryId):
            try:
                actor = self._webActor(userId, 'admin')
                if not categoryId:
                    raise ValueError('Create and select a category before adding a product.')
                if stock is None or int(stock) != stock:
                    raise ValueError('Stock must be a whole number.')
                self.productService.addProduct(actor, name, description, price, int(stock), categoryId)
                products = self.productService.listProducts(actor)
                return 'Product added.', productCards(actor, products)
            except (ECommerceError, ValueError, TypeError, OSError) as error:
                return f'Could not add product: {error}', gr.update()

        css = """
        .store-header { padding: 22px; border-radius: 16px; color: white; background: linear-gradient(110deg,#f05a28,#ff9038); }
        .products { display: grid; grid-template-columns: repeat(auto-fill,minmax(210px,1fr)); gap: 14px; }
        .card { padding: 16px; border: 1px solid #eee; border-radius: 12px; background: white; }
        .card small, .card strong { color: #e45123; } .card span { float: right; color: #777; }
        .empty { padding: 24px; text-align: center; border: 1px dashed #ccc; border-radius: 12px; }
        """
        with gr.Blocks(title='Everyday Market') as demo:
            gr.HTML('<header class="store-header"><h1>Everyday Market</h1><p>Discover great finds, all in one place.</p></header>')
            gr.Markdown('### Choose how you would like to continue')
            userState = gr.State(None)
            role = gr.Radio(['Administrator', 'Customer'], value=None, label='Continue as')

            customerAuth = gr.Column(visible=False)
            with customerAuth:
                with gr.Tabs():
                    with gr.Tab('Sign in'):
                        customerEmail = gr.Textbox(label='Email', placeholder='you@gmail.com')
                        customerPassword = gr.Textbox(label='Password', type='password')
                        customerLogin = gr.Button('Sign in', variant='primary')
                    with gr.Tab('Register'):
                        customerName = gr.Textbox(label='First name')
                        customerSurname = gr.Textbox(label='Last name')
                        registerEmail = gr.Textbox(label='Email', placeholder='you@gmail.com')
                        registerPassword = gr.Textbox(label='Password', type='password')
                        registerConfirm = gr.Textbox(label='Confirm password', type='password')
                        registerButton = gr.Button('Create customer account')
                customerMessage = gr.Markdown()

            adminAuth = gr.Column(visible=False)
            with adminAuth:
                with gr.Tabs():
                    with gr.Tab('Sign in'):
                        adminEmail = gr.Textbox(label='Email', placeholder='admin@gmail.com')
                        adminPassword = gr.Textbox(label='Password', type='password')
                        adminLogin = gr.Button('Sign in as administrator', variant='primary')
                        adminMessage = gr.Markdown()
                    with gr.Tab('Register'):
                        adminRegisterName = gr.Textbox(label='First name')
                        adminRegisterSurname = gr.Textbox(label='Last name')
                        adminRegisterEmail = gr.Textbox(label='Email', placeholder='you@gmail.com')
                        adminRegisterPassword = gr.Textbox(label='Password', type='password')
                        adminRegisterConfirm = gr.Textbox(label='Confirm password', type='password')
                        registerAdminButton = gr.Button('Create administrator account', variant='primary')
                        registerAdminMessage = gr.Markdown()
                    registerAdminButton.click(
                        registerAdmin,
                        [
                            adminRegisterName,
                            adminRegisterSurname,
                            adminRegisterEmail,
                            adminRegisterPassword,
                            adminRegisterConfirm,
                        ],
                        registerAdminMessage,
                    )

            customerStore = gr.Column(visible=False)
            with customerStore:
                gr.Markdown('### Browse products')
                with gr.Row():
                    search = gr.Textbox(label='Search', placeholder='Product or category')
                    searchButton = gr.Button('Search')
                searchMessage = gr.Markdown()
                catalog = gr.HTML()
                with gr.Row():
                    selectedProduct = gr.Dropdown(label='Product', choices=[], value=None)
                    quantity = gr.Number(label='Quantity', value=1, minimum=1, precision=0)
                    addButton = gr.Button('Add to cart')
                cartMessage = gr.Markdown()
                cart = gr.Markdown()
                with gr.Row():
                    address = gr.Textbox(label='Shipping address', scale=4)
                    checkoutButton = gr.Button('Place order', variant='primary')
                customerLogout = gr.Button('Sign out')

            adminStore = gr.Column(visible=False)
            with adminStore:
                gr.Markdown('### Catalog management')
                with gr.Tabs():
                    with gr.Tab('Products'):
                        adminCatalog = gr.HTML()
                        productName = gr.Textbox(label='Product name')
                        productDescription = gr.Textbox(label='Description')
                        productPrice = gr.Number(label='Price (AZN)', minimum=0)
                        productStock = gr.Number(label='Stock', minimum=0, precision=0)
                        productCategory = gr.Dropdown(label='Category', choices=[], value=None)
                        addProductButton = gr.Button('Add product', variant='primary')
                        productMessage = gr.Markdown()
                    with gr.Tab('Categories'):
                        categoryName = gr.Textbox(label='Category name')
                        categoryDescription = gr.Textbox(label='Description')
                        addCategoryButton = gr.Button('Add category', variant='primary')
                        categoryMessage = gr.Markdown()
                    with gr.Tab('Customers'):
                        refreshCustomersButton = gr.Button('Refresh customers')
                        customerListMessage = gr.Markdown()
                        customerTable = gr.Dataframe(
                            headers=['Customer ID', 'First name', 'Last name', 'Email', 'Status', 'Created'],
                            datatype='str',
                            value=[],
                            interactive=False,
                            show_search='filter',
                        )
                    with gr.Tab('Profile'):
                        adminProfileName = gr.Textbox(label='First name')
                        adminProfileSurname = gr.Textbox(label='Last name')
                        adminProfileEmail = gr.Textbox(label='Email')
                        saveAdminProfileButton = gr.Button('Update profile', variant='primary')
                        adminProfileMessage = gr.Markdown()
                        gr.Markdown('### Change password')
                        profileCurrentPassword = gr.Textbox(label='Current password', type='password')
                        profileNewPassword = gr.Textbox(label='New password', type='password')
                        profileConfirmPassword = gr.Textbox(label='Confirm new password', type='password')
                        updateAdminPasswordButton = gr.Button('Update password')
                        adminPasswordMessage = gr.Markdown()
                adminLogout = gr.Button('Sign out')

            role.change(lambda choice: (gr.update(visible=choice == 'Customer'), gr.update(visible=choice == 'Administrator'), gr.update(visible=False), gr.update(visible=False), None), role, [customerAuth, adminAuth, customerStore, adminStore, userState])
            customerLogin.click(customerSignIn, [customerEmail, customerPassword], [userState, customerMessage, customerAuth, customerStore, catalog, selectedProduct, cart])
            registerButton.click(registerCustomer, [customerName, customerSurname, registerEmail, registerPassword, registerConfirm], customerMessage)
            adminLogin.click(adminSignIn, [adminEmail, adminPassword], [userState, adminMessage, adminAuth, adminStore, productCategory, adminCatalog, adminProfileName, adminProfileSurname, adminProfileEmail, customerTable, customerListMessage])
            refreshCustomersButton.click(
                refreshCustomers,
                [userState],
                [customerTable, customerListMessage],
            )
            saveAdminProfileButton.click(
                saveAdminProfile,
                [userState, adminProfileName, adminProfileSurname, adminProfileEmail],
                [adminProfileMessage, adminProfileName, adminProfileSurname, adminProfileEmail],
            )
            updateAdminPasswordButton.click(
                updateAdminPassword,
                [userState, profileCurrentPassword, profileNewPassword, profileConfirmPassword],
                [adminPasswordMessage, profileCurrentPassword, profileNewPassword, profileConfirmPassword],
            )
            searchButton.click(refreshProducts, [userState, search], [catalog, selectedProduct, searchMessage])
            addButton.click(addToCart, [userState, selectedProduct, quantity], [cartMessage, cart])
            checkoutButton.click(checkout, [userState, address], [cartMessage, cart])
            addCategoryButton.click(addCategory, [userState, categoryName, categoryDescription], [categoryMessage, productCategory])
            addProductButton.click(addProduct, [userState, productName, productDescription, productPrice, productStock, productCategory], [productMessage, adminCatalog])
            customerLogout.click(lambda: (None, gr.update(visible=True), gr.update(visible=False), 'Signed out.'), outputs=[userState, customerAuth, customerStore, customerMessage])
            adminLogout.click(lambda: (None, gr.update(visible=True), gr.update(visible=False), 'Signed out.'), outputs=[userState, adminAuth, adminStore, adminMessage])

        _, localUrl, _ = demo.launch(
            server_name='127.0.0.1',
            inbrowser=True,
            share=False,
            prevent_thread_lock=True,
            theme=gr.themes.Soft(primary_hue='orange'),
            css=css,
        )
        print(f'Open the storefront at: {localUrl}', flush=True)
        demo.block_thread()
    def _webActor(self, userId, expectedRole):
        if not userId:
            raise ECommerceError("Please sign in again.")
        record = self.userRepository.getById(userId)
        if record is None:
            raise ECommerceError("Your account is no longer available. Please sign in again.")
        actor = self.authService._toUser(record)
        if actor.role != expectedRole or actor.isBlocked:
            raise ECommerceError("This account cannot perform the requested action.")
        return actor

    def _createInitialAdminIfNeeded(self):
        if any(
            user.get("role") == "admin"
            for user in self.userRepository.getAll()
        ):
            return

        print("\nFirst run: create the initial admin account.")
        while True:
            try:
                name = input("Admin name: ").strip()
                surname = input("Admin surname: ").strip()
                email = input("Admin email: ").strip()
                password = getpass("Admin password: ")
                confirmation = getpass("Confirm admin password: ")
                admin = self.authService.createInitialAdmin(
                    name,
                    surname,
                    email,
                    password,
                    confirmation,
                )
                print(f"Admin account created for {admin.email}.\n")
                return
            except (ECommerceError, ValueError, TypeError) as error:
                print(f"Could not create admin: {error}\nPlease try again.")

    def mainMenu(self):
        while True:
            print(
                "\n================================\n"
                "       E-COMMERCE SYSTEM\n"
                "================================\n"
                "1. Continue as Administrator\n"
                "2. Continue as Customer\n"
                "0. Exit"
            )
            choice = input("Choose an option: ").strip()
            if choice == "1":
                self._adminEntry()
            elif choice == "2":
                self._customerEntry()
            elif choice == "0":
                print("Goodbye.")
                return
            else:
                print("Invalid option. Choose 1, 2, or 0.")

    def _adminEntry(self):
        self._createInitialAdminIfNeeded()
        if any(
            user.get("role") == "admin"
            for user in self.userRepository.getAll()
        ):
            self._login(expectedRole="admin")

    def _customerEntry(self):
        while True:
            print(
                "\nCUSTOMER ACCOUNT\n"
                "1. Sign in\n"
                "2. Register\n"
                "0. Back"
            )
            choice = input("Choose an option: ").strip()
            if choice == "1":
                self._login(expectedRole="customer")
            elif choice == "2":
                self._register()
            elif choice == "0":
                return
            else:
                print("Invalid option. Choose 1, 2, or 0.")

    def _register(self):
        try:
            name = input("Name: ").strip()
            surname = input("Surname: ").strip()
            email = input("Email: ").strip()
            password = getpass("Password: ")
            confirmation = getpass("Confirm password: ")
            customer = self.authService.register(
                name,
                surname,
                email,
                password,
                confirmation,
            )
            print(f"Customer account created for {customer.email}.")
        except (ECommerceError, ValueError, TypeError) as error:
            print(f"Registration failed: {error}")

    def _login(self, expectedRole=None):
        try:
            email = input("Email: ").strip()
            password = getpass("Password: ")
            user = self.authService.login(email, password)
        except (ECommerceError, ValueError, TypeError) as error:
            print(f"Login failed: {error}")
            return

        if expectedRole is not None and user.role != expectedRole:
            roleName = "administrator" if expectedRole == "admin" else "customer"
            print(f"Login failed: This account is not an active {roleName} account.")
            return

        if user.role == "admin":
            self._adminMenu(user)
        else:
            self._customerMenu(user)

    def _adminMenu(self, admin):
        while True:
            print(
                f"\n================================\n"
                f"           ADMIN PANEL\n"
                f"================================\n"
                f"{admin.getDashboard()}\n"
                "1. Manage Products\n"
                "2. Manage Categories\n"
                "3. Manage Orders\n"
                "4. Manage Customers\n"
                "5. Dashboard Statistics\n"
                "6. Update Profile\n"
                "0. Logout"
            )
            choice = input("Choose an option: ").strip()
            actions = {
                "1": lambda: self._adminProducts(admin),
                "2": lambda: self._adminCategories(admin),
                "3": lambda: self._adminOrders(admin),
                "4": lambda: self._adminCustomers(admin),
                "5": lambda: self._showStatistics(admin),
                "6": lambda: self._adminProfile(admin),
            }
            if choice == "0":
                print("Logged out.")
                return
            action = actions.get(choice)
            if action is None:
                print("Invalid option.")
            else:
                self._runAction(action)

    def _adminProfile(self, admin):
        print(admin.getProfileData())
        print("1. Update name, surname and email")
        print("2. Change password")
        print("0. Back")
        choice = input("Choose an option: ").strip()
        if choice == "1":
            updated = self.userService.updateAdminProfile(
                admin,
                name=input("New name: "),
                surname=input("New surname: "),
                email=input("New email: "),
            )
            print(f"Profile updated for {updated.email}.")
        elif choice == "2":
            self._runAction(lambda: self._changePassword(admin))
        elif choice != "0":
            print("Invalid option.")

    def _adminProducts(self, admin):
        while True:
            print(
                "\nPRODUCT MANAGEMENT\n"
                "1. Add product\n"
                "2. Show products\n"
                "3. Update product\n"
                "4. Deactivate product\n"
                "5. Search products\n"
                "0. Back"
            )
            choice = input("Choose an option: ").strip()
            if choice == "0":
                return
            if choice == "1":
                self._runAction(lambda: self._addProduct(admin))
            elif choice == "2":
                self._showProducts(
                    admin,
                    self.productService.listProducts(admin),
                )
            elif choice == "3":
                self._runAction(lambda: self._updateProduct(admin))
            elif choice == "4":
                self._runAction(lambda: self._deactivateProduct(admin))
            elif choice == "5":
                self._runAction(lambda: self._searchProducts(admin))
            else:
                print("Invalid option.")

    def _addProduct(self, admin):
        product = self.productService.addProduct(
            admin,
            input("Name: "),
            input("Description: "),
            self._readFloat("Price: "),
            self._readInt("Stock: "),
            input("Category ID: ").strip(),
        )
        print(f"Product created with ID {product.id}.")

    def _updateProduct(self, admin):
        productId = input("Product ID: ").strip()
        current = self.productService.getProduct(admin, productId)
        print("Enter the new values.")
        updated = self.productService.updateProduct(
            admin,
            productId,
            input(f"Name [{current.name}]: ").strip() or current.name,
            input(f"Description [{current.description}]: ").strip()
            or current.description,
            self._readFloat(f"Price [{current.price}]: ", current.price),
            self._readInt(f"Stock [{current.stock}]: ", current.stock),
            input(f"Category ID [{current.categoryId}]: ").strip()
            or current.categoryId,
        )
        print(f"Updated {updated.name}.")

    def _deactivateProduct(self, admin):
        productId = input("Product ID to deactivate: ").strip()
        if input("Confirm deactivation? (y/n): ").strip().lower() != "y":
            print("Cancelled.")
            return
        product = self.productService.deleteProduct(admin, productId)
        print(f"Deactivated {product.name}.")

    def _searchProducts(self, admin):
        query = input("Search by ID, name, or category: ")
        self._showProducts(admin, self.productService.searchProducts(admin, query))

    def _adminCategories(self, admin):
        while True:
            print(
                "\nCATEGORY MANAGEMENT\n"
                "1. Add category\n"
                "2. Show categories\n"
                "3. Update category\n"
                "4. Deactivate category\n"
                "5. Search categories\n"
                "0. Back"
            )
            choice = input("Choose an option: ").strip()
            if choice == "0":
                return
            if choice == "1":
                self._runAction(
                    lambda: self._addCategory(admin)
                )
            elif choice == "2":
                self._showCategories(
                    self.categoryService.listCategories(admin, includeInactive=True)
                )
            elif choice == "3":
                self._runAction(lambda: self._updateCategory(admin))
            elif choice == "4":
                self._runAction(lambda: self._deactivateCategory(admin))
            elif choice == "5":
                self._runAction(lambda: self._searchCategories(admin))
            else:
                print("Invalid option.")

    def _addCategory(self, admin):
        category = self.categoryService.addCategory(
            admin,
            input("Name: "),
            input("Description: "),
        )
        print(f"Category created with ID {category.id}.")

    def _updateCategory(self, admin):
        categoryId = input("Category ID: ").strip()
        category = self.categoryService.getCategory(admin, categoryId)
        self.categoryService.updateCategory(
            admin,
            categoryId,
            input(f"Name [{category.name}]: ").strip() or category.name,
            input(f"Description [{category.description}]: ").strip()
            or category.description,
        )
        print("Category updated.")

    def _deactivateCategory(self, admin):
        categoryId = input("Category ID to deactivate: ").strip()
        if input("Confirm deactivation? (y/n): ").strip().lower() != "y":
            print("Cancelled.")
            return
        category = self.categoryService.deleteCategory(admin, categoryId)
        print(f"Deactivated {category.name}.")

    def _searchCategories(self, admin):
        query = input("Search by ID or name: ")
        self._showCategories(
            self.categoryService.searchCategories(admin, query)
        )

    def _adminOrders(self, admin):
        while True:
            print(
                "\nORDER MANAGEMENT\n"
                "1. Show all orders\n"
                "2. Search order by ID\n"
                "3. Filter by status\n"
                "4. Update order status\n"
                "0. Back"
            )
            choice = input("Choose an option: ").strip()
            if choice == "0":
                return
            if choice == "1":
                self._showOrders(self.orderService.listAllOrders(admin))
            elif choice == "2":
                self._runAction(lambda: self._showOrderDetails(
                    self.orderService.searchOrder(
                        admin,
                        input("Order ID: ").strip(),
                    )
                ))
            elif choice == "3":
                self._runAction(lambda: self._filterOrders(admin))
            elif choice == "4":
                self._runAction(lambda: self._updateOrderStatus(admin))
            else:
                print("Invalid option.")

    def _filterOrders(self, admin):
        status = self._readStatus()
        self._showOrders(self.orderService.filterOrdersByStatus(admin, status))

    def _updateOrderStatus(self, admin):
        orderId = input("Order ID: ").strip()
        status = self._readStatus()
        order = self.orderService.updateOrderStatus(admin, orderId, status)
        print(f"Order status is now {order.status}.")

    def _adminCustomers(self, admin):
        while True:
            print(
                "\nCUSTOMER MANAGEMENT\n"
                "1. Show customers\n"
                "2. Search customer by ID\n"
                "3. Search customer by email\n"
                "4. View customer orders\n"
                "5. Block customer\n"
                "6. Unblock customer\n"
                "0. Back"
            )
            choice = input("Choose an option: ").strip()
            if choice == "0":
                return
            if choice == "1":
                for customer in self.userService.listCustomers(admin):
                    print(
                        f"{customer.id} | {customer.getFullName()} | "
                        f"{customer.email} | blocked={customer.isBlocked}"
                    )
            elif choice == "2":
                self._runAction(lambda: self._showCustomer(
                    self.userService.getCustomer(
                        admin,
                        input("Customer ID: ").strip(),
                    )
                ))
            elif choice == "3":
                self._runAction(lambda: self._showCustomer(
                    self.userService.searchCustomerByEmail(
                        admin,
                        input("Customer email: ").strip(),
                    )
                ))
            elif choice == "4":
                self._runAction(lambda: self._showCustomerOrders(admin))
            elif choice == "5":
                self._runAction(lambda: self._blockCustomer(admin, True))
            elif choice == "6":
                self._runAction(lambda: self._blockCustomer(admin, False))
            else:
                print("Invalid option.")

    def _showCustomer(self, customer):
        print(customer.getProfileData())

    def _showCustomerOrders(self, admin):
        customerId = input("Customer ID: ").strip()
        for order in self.userService.getCustomerOrders(admin, customerId):
            print(order)

    def _blockCustomer(self, admin, blocked):
        customerId = input("Customer ID: ").strip()
        if blocked:
            customer = self.userService.blockCustomer(admin, customerId)
            print(f"Blocked {customer.email}.")
        else:
            customer = self.userService.unblockCustomer(admin, customerId)
            print(f"Unblocked {customer.email}.")

    def _showStatistics(self, admin):
        stats = self.orderService.dashboardStatistics(
            admin,
            self.userRepository,
        )
        for key, value in stats.items():
            if key == "totalRevenue":
                print("Total Revenue: {:.2f} AZN".format(value))
            else:
                print(f"{key}: {value}")

    def _customerMenu(self, customer):
        while True:
            print(
                f"\n================================\n"
                f"          CUSTOMER PANEL\n"
                f"================================\n"
                f"{customer.getDashboard()}\n"
                "1. Browse Products\n"
                "2. Search Products\n"
                "3. Filter Products\n"
                "4. View Product Details\n"
                "5. My Shopping Cart\n"
                "6. My Orders\n"
                "7. My Profile\n"
                "8. Change Password\n"
                "0. Logout"
            )
            choice = input("Choose an option: ").strip()
            actions = {
                "1": lambda: self._showProducts(
                    customer,
                    self.productService.listProducts(customer),
                ),
                "2": lambda: self._customerSearchProducts(customer),
                "3": lambda: self._customerFilterProducts(customer),
                "4": lambda: self._customerProductDetails(customer),
                "5": lambda: self._customerCart(customer),
                "6": lambda: self._customerOrders(customer),
                "7": lambda: self._customerProfile(customer),
                "8": lambda: self._changePassword(customer),
            }
            if choice == "0":
                print("Logged out.")
                return
            action = actions.get(choice)
            if action is None:
                print("Invalid option.")
            else:
                self._runAction(action)

    def _customerSearchProducts(self, customer):
        query = input("Search by product ID, name, or category: ")
        self._showProducts(
            customer,
            self.productService.searchProducts(customer, query),
        )

    def _customerFilterProducts(self, customer):
        categoryId = input("Category ID (leave empty for any): ").strip() or None
        minimum = self._optionalFloat("Minimum price (empty for none): ")
        maximum = self._optionalFloat("Maximum price (empty for none): ")
        available = input("Only available products? (y/n): ").strip().lower() == "y"
        sortBy = input(
            "Sort (1 low-to-high, 2 high-to-low, Enter none): "
        ).strip()
        sorting = {"1": "lowToHigh", "2": "highToLow"}.get(sortBy)
        products = self.productService.filterProducts(
            customer,
            categoryId=categoryId,
            minimumPrice=minimum,
            maximumPrice=maximum,
            availableOnly=available,
            sortBy=sorting,
        )
        self._showProducts(customer, products)

    def _customerProductDetails(self, customer):
        product = self.productService.getProduct(
            customer,
            input("Product ID: ").strip(),
        )
        categories = {
            item.id: item.name
            for item in self.categoryService.listCategories(customer)
        }
        stock = str(product.stock) if product.stock else "Out of Stock"
        print(
            f"Name: {product.name}\n"
            f"Description: {product.description}\n"
            f"Price: {product.price:.2f} AZN\n"
            f"Stock: {stock}\n"
            f"Category: {categories.get(product.categoryId, 'Unknown')}"
        )

    def _customerCart(self, customer):
        while True:
            cart = self.cartService.getCart(customer)
            print(
                "\nSHOPPING CART\n"
                "1. View cart\n"
                "2. Add product\n"
                "3. Update quantity\n"
                "4. Remove product\n"
                "5. Clear cart\n"
                "6. Checkout\n"
                "0. Back"
            )
            choice = input("Choose an option: ").strip()
            if choice == "0":
                return
            if choice == "1":
                self._showCart(cart)
            elif choice == "2":
                self._runAction(lambda: self._addToCart(customer))
            elif choice == "3":
                self._runAction(lambda: self._updateCartQuantity(customer))
            elif choice == "4":
                self._runAction(lambda: self._removeFromCart(customer))
            elif choice == "5":
                self._runAction(lambda: self._clearCart(customer))
            elif choice == "6":
                self._runAction(lambda: self._checkout(customer))
            else:
                print("Invalid option.")

    def _addToCart(self, customer):
        productId = input("Product ID: ").strip()
        quantity = self._readInt("Quantity: ")
        cart = self.cartService.addToCart(customer, productId, quantity)
        print(f"Cart total: {cart.calculateTotal():.2f} AZN")

    def _updateCartQuantity(self, customer):
        productId = input("Product ID: ").strip()
        quantity = self._readInt("New quantity (0 removes item): ")
        cart = self.cartService.updateQuantity(customer, productId, quantity)
        print(f"Cart total: {cart.calculateTotal():.2f} AZN")

    def _removeFromCart(self, customer):
        productId = input("Product ID: ").strip()
        if input("Confirm removal? (y/n): ").strip().lower() != "y":
            print("Cancelled.")
            return
        self.cartService.removeFromCart(customer, productId)
        print("Product removed from cart.")

    def _clearCart(self, customer):
        if input("Confirm clearing the entire cart? (y/n): ").strip().lower() != "y":
            print("Cancelled.")
            return
        self.cartService.clearCart(customer)
        print("Cart cleared.")

    def _checkout(self, customer):
        self._showCart(self.cartService.getCart(customer))
        if input("Place this order? (y/n): ").strip().lower() != "y":
            print("Checkout cancelled.")
            return
        order = self.orderService.checkout(
            customer,
            input("Shipping address: ").strip(),
        )
        print(f"Order {order.id} created. Total: {order.totalPrice:.2f} AZN")

    def _customerOrders(self, customer):
        while True:
            print(
                "\nMY ORDERS\n"
                "1. Show all my orders\n"
                "2. View order details\n"
                "3. Search by order ID\n"
                "4. Filter by status\n"
                "5. Cancel order\n"
                "0. Back"
            )
            choice = input("Choose an option: ").strip()
            if choice == "0":
                return
            if choice == "1":
                self._showOrders(self.orderService.listMyOrders(customer))
            elif choice == "2":
                self._runAction(lambda: self._showOrderDetails(
                    self.orderService.getMyOrder(
                        customer,
                        input("Order ID: ").strip(),
                    )
                ))
            elif choice == "3":
                self._runAction(lambda: self._showOrders(
                    self.orderService.searchMyOrders(
                        customer,
                        orderId=input("Order ID: ").strip(),
                    )
                ))
            elif choice == "4":
                self._runAction(lambda: self._showOrders(
                    self.orderService.searchMyOrders(
                        customer,
                        status=self._readStatus(),
                    )
                ))
            elif choice == "5":
                self._runAction(lambda: self._cancelCustomerOrder(customer))
            else:
                print("Invalid option.")

    def _cancelCustomerOrder(self, customer):
        orderId = input("Order ID: ").strip()
        if input("Confirm cancellation? (y/n): ").strip().lower() != "y":
            print("Cancelled.")
            return
        order = self.orderService.cancelMyOrder(customer, orderId)
        print(f"Order {order.id} cancelled; stock was restored.")

    def _customerProfile(self, customer):
        print(customer.getProfileData())
        print("1. Update name")
        print("2. Update surname")
        print("0. Back")
        choice = input("Choose an option: ").strip()
        if choice == "1":
            self._runAction(
                lambda: self.userService.updateProfile(
                    customer,
                    name=input("New name: "),
                )
            )
        elif choice == "2":
            self._runAction(
                lambda: self.userService.updateProfile(
                    customer,
                    surname=input("New surname: "),
                )
            )
        elif choice != "0":
            print("Invalid option.")

    def _changePassword(self, user):
        current = getpass("Current password: ")
        newPassword = getpass("New password: ")
        confirmation = getpass("Confirm new password: ")
        updated = self.authService.changePassword(
            user,
            current,
            newPassword,
            confirmation,
        )
        print(f"Password updated for {updated.email}.")

    def _showProducts(self, actor, products):
        categories = {
            item.id: item.name
            for item in self.categoryService.listCategories(
                actor,
                includeInactive=actor.role == "admin",
            )
        }
        if not products:
            print("No products found.")
            return
        for product in products:
            status = "Active" if product.isActive else "Inactive"
            print(
                f"{product.id} | {product.name} | {product.price:.2f} AZN | "
                f"stock={product.stock} | "
                f"category={categories.get(product.categoryId, 'Unknown')} | "
                f"{status}"
            )

    @staticmethod
    def _showCategories(categories):
        if not categories:
            print("No categories found.")
            return
        for category in categories:
            status = "Active" if category.isActive else "Inactive"
            print(f"{category.id} | {category.name} | {status} | {category.description}")

    @staticmethod
    def _showCart(cart):
        if not cart.items:
            print("Cart is empty.")
            return
        for item in cart.items:
            print(
                f"{item.name} | {item.unitPrice:.2f} AZN x {item.quantity} "
                f"= {item.subtotal:.2f} AZN"
            )
        print(f"Total: {cart.calculateTotal():.2f} AZN")

    @staticmethod
    def _showOrders(orders):
        if not orders:
            print("No orders found.")
            return
        for order in orders:
            print(
                f"{order.id} | {order.customerName} | "
                f"{order.status} | {order.totalPrice:.2f} AZN"
            )

    @staticmethod
    def _showOrderDetails(order):
        print(
            f"Order ID: {order.id}\n"
            f"Customer: {order.customerName} ({order.customerId})\n"
            f"Date: {order.orderDate}\n"
            f"Status: {order.status}\n"
            f"Shipping address: {order.shippingAddress}"
        )
        for item in order.items:
            print(
                f"- {item.name}: {item.unitPrice:.2f} AZN x {item.quantity} "
                f"= {item.subtotal:.2f} AZN"
            )
        print(f"Total: {order.totalPrice:.2f} AZN")

    @staticmethod
    def _readStatus():
        statuses = ("Pending", "Confirmed", "Processing", "Shipped", "Delivered", "Cancelled")
        print("Statuses: " + ", ".join(statuses))
        while True:
            status = input("Status: ").strip().title()
            try:
                return validateOrderStatus(status)
            except ECommerceError as error:
                print(error)

    @staticmethod
    def _readInt(prompt, default=None):
        while True:
            value = input(prompt).strip()
            if not value and default is not None:
                return default
            try:
                return int(value)
            except ValueError:
                print("Enter a whole number.")

    @staticmethod
    def _readFloat(prompt, default=None):
        while True:
            value = input(prompt).strip()
            if not value and default is not None:
                return default
            try:
                return float(value)
            except ValueError:
                print("Enter a number.")

    @staticmethod
    def _optionalFloat(prompt):
        while True:
            value = input(prompt).strip()
            if not value:
                return None
            try:
                return float(value)
            except ValueError:
                print("Enter a number or leave the field empty.")

    @staticmethod
    def _runAction(action):
        try:
            return action()
        except (ECommerceError, ValueError, TypeError, OSError) as error:
            print(f"Error: {error}")
            return None


def main(argv=None):
    parser = argparse.ArgumentParser(description="E-Commerce management system")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--web",
        action="store_true",
        help="launch the Gradio storefront (the default)",
    )
    mode.add_argument(
        "--console",
        action="store_true",
        help="launch the console menus",
    )
    arguments = parser.parse_args(argv)
    application = ECommerceApplication()
    if arguments.console:
        application.start()
    else:
        application.runWeb()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nProgram stopped.")
    except (ECommerceError, OSError, TypeError, ValueError) as error:
        print(f"Application error: {error}")