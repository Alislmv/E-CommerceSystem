class Helper:
    @staticmethod
    def validateProductData(productData):
        if not isinstance(productData, dict):
            raise ValueError("Product data must be a dictionary.")
        requiredFields = ['productID', 'name']
        for field in requiredFields:
            if field not in productData:
                raise ValueError(f"Missing required field: {field}")