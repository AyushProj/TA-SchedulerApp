from uuid import UUID

class Admin(User):

    def create_course(self, dto):
        pass

    def create_staff_account(self, dto):
        pass

    def assign_staff_to_section(self, user_id: UUID, section_id: UUID):
        pass

    def edit_staff_account(self, user_id: UUID, section_id: UUID):
        pass

    def delete_staff_account(self, user_id: UUID, section_id: UUID):
        pass

