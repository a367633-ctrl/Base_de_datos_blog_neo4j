from config.database import Neo4jConnection


class ArticleRepository:
    def __init__(self):
        self.db = Neo4jConnection()

    def create(self, author_email: str, title: str, date: str, text: str):
        query = """
        MATCH (u:User {email: $email})
        CREATE (a:Article {title: $title, date: $date, text: $text})
        CREATE (u)-[:WROTE]->(a)
        RETURN a.title AS title, a.date AS date, a.text AS text, u.email AS author
        """
        with self.db.get_session() as session:
            rec = session.run(
                query,
                email=author_email.strip().lower(),
                title=title.strip(),
                date=date.strip(),
                text=text.strip()
            ).single()
            return dict(rec) if rec else None

    def get_all(self):
        query = """
        MATCH (u:User)-[:WROTE]->(a:Article)
        OPTIONAL MATCH (a)-[:TAGGED_WITH]->(t:Tag)
        OPTIONAL MATCH (a)-[:IN_CATEGORY]->(c:Category)
        RETURN a.title AS title,
               a.date AS date,
               a.text AS text,
               u.email AS author_email,
               u.name AS author_name,
               collect(DISTINCT t.name) AS tags,
               collect(DISTINCT c.name) AS categories
        ORDER BY a.date DESC
        """
        with self.db.get_session() as session:
            return [dict(r) for r in session.run(query)]

    def search_by_title(self, title: str):
        query = """
        MATCH (u:User)-[:WROTE]->(a:Article)
        WHERE toLower(a.title) CONTAINS toLower($title)
        OPTIONAL MATCH (a)-[:TAGGED_WITH]->(t:Tag)
        OPTIONAL MATCH (a)-[:IN_CATEGORY]->(c:Category)
        RETURN a.title AS title,
               a.date AS date,
               a.text AS text,
               u.email AS author_email,
               u.name AS author_name,
               collect(DISTINCT t.name) AS tags,
               collect(DISTINCT c.name) AS categories
        """
        with self.db.get_session() as session:
            return [dict(r) for r in session.run(query, title=title.strip())]

    def update(self, title: str, new_date: str, new_text: str):
        query = """
        MATCH (a:Article {title: $title})
        SET a.date = $date, a.text = $text
        RETURN a.title AS title
        """
        with self.db.get_session() as session:
            rec = session.run(
                query,
                title=title.strip(),
                date=new_date.strip(),
                text=new_text.strip()
            ).single()
            return dict(rec) if rec else None

    def delete(self, title: str):
        query = """
        MATCH (a:Article {title: $title})
        OPTIONAL MATCH (a)-[:HAS_COMMENT]->(com:Comment)
        DETACH DELETE com, a
        """
        with self.db.get_session() as session:
            session.run(query, title=title.strip())
