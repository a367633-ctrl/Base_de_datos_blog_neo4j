from config.database import Neo4jConnection


class UserRepository:
    def __init__(self):
        self.db = Neo4jConnection()

    def create(self, name: str, email: str):
        query = """
        CREATE (u:User {name: $name, email: $email})
        RETURN u.name AS name, u.email AS email
        """
        with self.db.get_session() as session:
            rec = session.run(query, name=name.strip(), email=email.strip().lower()).single()
            return dict(rec) if rec else None

    def get_all(self):
        query = "MATCH (u:User) RETURN u.name AS name, u.email AS email ORDER BY u.name"
        with self.db.get_session() as session:
            return [dict(r) for r in session.run(query)]

    def search_by_email(self, email: str):
        query = """
        MATCH (u:User)
        WHERE toLower(u.email) CONTAINS toLower($email)
        RETURN u.name AS name, u.email AS email
        """
        with self.db.get_session() as session:
            return [dict(r) for r in session.run(query, email=email.strip())]

    def update(self, email: str, new_name: str):
        query = """
        MATCH (u:User {email: $email})
        SET u.name = $new_name
        RETURN u.name AS name, u.email AS email
        """
        with self.db.get_session() as session:
            rec = session.run(query, email=email.strip().lower(), new_name=new_name.strip()).single()
            return dict(rec) if rec else None

    def delete(self, email: str):
        query = "MATCH (u:User {email: $email}) DETACH DELETE u"
        with self.db.get_session() as session:
            session.run(query, email=email.strip().lower())
