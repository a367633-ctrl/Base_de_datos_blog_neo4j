from config.database import Neo4jConnection


class CategoryRepository:
    def __init__(self):
        self.db = Neo4jConnection()

    def create(self, name: str, url: str):
        query = "CREATE (c:Category {name: $name, url: $url}) RETURN c.name AS name, c.url AS url"
        with self.db.get_session() as session:
            rec = session.run(query, name=name.strip(), url=url.strip()).single()
            return dict(rec) if rec else None

    def get_all(self):
        query = "MATCH (c:Category) RETURN c.name AS name, c.url AS url ORDER BY c.name"
        with self.db.get_session() as session:
            return [dict(r) for r in session.run(query)]

    def search_by_name(self, name: str):
        query = """
        MATCH (c:Category)
        WHERE toLower(c.name) CONTAINS toLower($name)
        RETURN c.name AS name, c.url AS url
        """
        with self.db.get_session() as session:
            return [dict(r) for r in session.run(query, name=name.strip())]

    def update(self, name: str, new_url: str):
        query = """
        MATCH (c:Category {name: $name})
        SET c.url = $url
        RETURN c.name AS name, c.url AS url
        """
        with self.db.get_session() as session:
            rec = session.run(query, name=name.strip(), url=new_url.strip()).single()
            return dict(rec) if rec else None

    def delete(self, name: str):
        query = "MATCH (c:Category {name: $name}) DETACH DELETE c"
        with self.db.get_session() as session:
            session.run(query, name=name.strip())

    def link_to_article(self, article_title: str, category_name: str):
        query = """
        MATCH (a:Article {title: $title})
        MATCH (c:Category {name: $cat})
        MERGE (a)-[:IN_CATEGORY]->(c)
        """
        with self.db.get_session() as session:
            session.run(query, title=article_title.strip(), cat=category_name.strip())

    def unlink_from_article(self, article_title: str, category_name: str):
        query = """
        MATCH (a:Article {title: $title})-[r:IN_CATEGORY]->(c:Category {name: $cat})
        DELETE r
        """
        with self.db.get_session() as session:
            session.run(query, title=article_title.strip(), cat=category_name.strip())

    def get_articles_by_category(self, category_name: str):
        query = """
        MATCH (u:User)-[:WROTE]->(a:Article)-[:IN_CATEGORY]->(c:Category {name: $cat})
        RETURN a.title AS title, a.date AS date, u.name AS author
        """
        with self.db.get_session() as session:
            return [dict(r) for r in session.run(query, cat=category_name.strip())]
