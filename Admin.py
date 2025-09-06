from User import User


class Admin(User):
    def __init__(self, user_id, name, address, mobile, password):
        super().__init__(user_id, name, address, mobile)
        self.password = password

    def display_details(self):
        print(f"Admin ID: {self.user_id}")
        print(f"Name: {self.name}")
        print(f"Address: {self.address}")
        print(f"Mobile: {self.mobile}")

    def update_info(self, name=None, address=None, mobile=None):
        if name:
            self.name = name
        if address:
            self.address = address
        if mobile:
            self.mobile = mobile
        return "Admin information updated successfully."

    def to_dict(self):
        d = self.to_dict_base()
        d["password"] = self.password
        return d

    @classmethod
    def from_dict(cls, data: dict):
        return cls(
            user_id=data["user_id"],
            name=data["name"],
            address=data["address"],
            mobile=data["mobile"],
            password=data.get("password", ""),
        )
