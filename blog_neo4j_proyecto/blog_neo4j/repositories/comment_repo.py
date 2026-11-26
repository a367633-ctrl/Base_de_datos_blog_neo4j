from config.database import Neo4jConnection


class CommentRepository:
    def __init__(self):
        self.db = Neo4jConnection()

    def create(self, user_email: str, article_title: str, name: str, url: str):
        query = """
        MATCH (u:User {email: $email})
        MATCH (a:Article {title: $title})
        CREATE (com:Comment {name: $name, url: $url})
        CREATE (u)-[:POSTED]->(com)
        CREATE (a)-[:HAS_COMMENT]->(com)
        RETURN com.name AS name, com.url AS url
        """
        with self.db.get_session() as session:
            rec = session.run(
                query,
                email=user_email.strip().lower(),
                title=article_title.strip(),
                name=name.strip(),
                url=url.strip()
            ).single()
            return dict(rec) if rec else None

    def get_all(self):
        query = """
        MATCH (u:User)-[:POSTED]->(com:Comment)<-[:HAS_COMMENT]-(a:Article)
        RETURN elementId(com) AS id,
               com.name AS name,
               com.url AS url,
               u.email AS user_email,
               a.title AS article_title
        """
        with self.db.get_session() as session:
            return [dict(r) for r in session.run(query)]

    def search_by_article(self, article_title: str):
        query = """
        MATCH (u:User)-[:POSTED]->(com:Comment)<-[:HAS_COMMENT]-(a:Article)
        WHERE toLower(a.title) CONTAINS toLower($title)
        RETURN elementId(com) AS id,
               com.name AS name,
               com.url AS url,
               u.email AS user_email,
               a.title AS article_title
        """
        with self.db.get_session() as session:
            return [dict(r) for r in session.run(query, title=article_title.strip())]

    def update(self, comment_id: str, new_name: str, new_url: str):
        query = """
        MATCH (com:Comment)
        WHERE elementId(com) = $id
        SET com.name = $name, com.url = $url
        RETURN com.name AS name
        """
        with self.db.get_session() as session:
            rec = session.run(query, id=comment_id, name=new_name.strip(), url=new_url.strip()).single()
            return dict(rec) if rec else None

    def delete(self, comment_id: str):
        query = """
        MATCH (com:Comment)
        WHERE elementId(com) = $id
        DETACH DELETE com
        """
        with self.db.get_session() as session:
            session.run(query, id=comment_id)
