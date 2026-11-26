from config.database import Neo4jConnection
from repositories.schema_repo import SchemaRepository
from repositories.user_repo import UserRepository
from repositories.article_repo import ArticleRepository
from repositories.comment_repo import CommentRepository
from repositories.tag_repo import TagRepository
from repositories.category_repo import CategoryRepository


def seed():
    db = Neo4jConnection()
    try:
        db.connect()
        SchemaRepository().init_constraints()

        u_repo = UserRepository()
        a_repo = ArticleRepository()
        c_repo = CommentRepository()
        t_repo = TagRepository()
        cat_repo = CategoryRepository()

        u_repo.create("Ana López", "ana@blog.com")
        u_repo.create("Carlos Ruiz", "carlos@blog.com")

        a_repo.create("ana@blog.com", "Introducción a Neo4j", "2026-11-26", "Modelado de grafos con Cypher.")
        a_repo.create("carlos@blog.com", "Python y Bases de Datos", "2026-11-26", "Uso del driver oficial de Neo4j.")

        t_repo.create("Neo4j", "/tags/neo4j")
        t_repo.create("Python", "/tags/python")
        cat_repo.create("Bases de Datos", "/categories/bases-de-datos")
        cat_repo.create("Programación", "/categories/programacion")

        t_repo.link_to_article("Introducción a Neo4j", "Neo4j")
        t_repo.link_to_article("Python y Bases de Datos", "Neo4j")
        t_repo.link_to_article("Python y Bases de Datos", "Python")
        cat_repo.link_to_article("Introducción a Neo4j", "Bases de Datos")
        cat_repo.link_to_article("Python y Bases de Datos", "Programación")

        c_repo.create("carlos@blog.com", "Introducción a Neo4j", "Gran artículo introductorio", "/comments/gran-articulo")
        c_repo.create("ana@blog.com", "Python y Bases de Datos", "Muy claro el ejemplo", "/comments/muy-claro")

        print("Base de datos poblada correctamente.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
