from config.database import Neo4jConnection


class TagRepository:
    def __init__(self):
        self.db = Neo4jConnection()

    def create(self, name: str, url: str):
        query = "CREATE (t:Tag {name: $name, url: $url}) RETURN t.name AS name, t.url AS url"
        with self.db.get_session() as session:
            rec = session.run(query, name=name.strip(), url=url.strip()).single()
            return dict(rec) if rec else None

    def get_all(self):
        query = "MATCH (t:Tag) RETURN t.name AS name, t.url AS url ORDER BY t.name"
        with self.db.get_session() as session:
            return [dict(r) for r in session.run(query)]

    def search_by_name(self, name: str):
        query = """
        MATCH (t:Tag)
        WHERE toLower(t.name) CONTAINS toLower($name)
        RETURN t.name AS name, t.url AS url
        """
        with self.db.get_session() as session:
            return [dict(r) for r in session.run(query, name=name.strip())]

    def update(self, name: str, new_url: str):
        query = """
        MATCH (t:Tag {name: $name})
        SET t.url = $url
        RETURN t.name AS name, t.url AS url
        """
        with self.db.get_session() as session:
            rec = session.run(query, name=name.strip(), url=new_url.strip()).single()
            return dict(rec) if rec else None

    def delete(self, name: str):
        query = "MATCH (t:Tag {name: $name}) DETACH DELETE t"
        with self.db.get_session() as session:
            session.run(query, name=name.strip())

    def link_to_article(self, article_title: str, tag_name: str):
        query = """
        MATCH (a:Article {title: $title})
        MATCH (t:Tag {name: $tag})
        MERGE (a)-[:TAGGED_WITH]->(t)
        """
        with self.db.get_session() as session:
            session.run(query, title=article_title.strip(), tag=tag_name.strip())

    def unlink_from_article(self, article_title: str, tag_name: str):
        query = """
        MATCH (a:Article {title: $title})-[r:TAGGED_WITH]->(t:Tag {name: $tag})
        DELETE r
        """
        with self.db.get_session() as session:
            session.run(query, title=article_title.strip(), tag=tag_name.strip())

    def get_articles_by_tag(self, tag_name: str):
        query = """
        MATCH (u:User)-[:WROTE]->(a:Article)-[:TAGGED_WITH]->(t:Tag {name: $tag})
        RETURN a.title AS title, a.date AS date, u.name AS author
        """
        with self.db.get_session() as session:
            return [dict(r) for r in session.run(query, tag=tag_name.strip())]
