from abc import ABC, abstractmethod


class User(ABC):
    def __init__(self, user_id, name, address, mobile):
        self.user_id = user_id
        self.name = name
        self.address = address
        self.mobile = mobile

    @abstractmethod
    def display_details(self):
        pass

    def to_dict_base(self):
        return {
            "user_id": self.user_id,
            "name": self.name,
            "address": self.address,
            "mobile": self.mobile,
        }
