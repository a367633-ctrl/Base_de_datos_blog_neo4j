from config.database import Neo4jConnection

db = Neo4jConnection()
lines = [
    "// === CONSTRAINTS ===",
    "CREATE CONSTRAINT user_email_unique IF NOT EXISTS FOR (u:User) REQUIRE u.email IS UNIQUE;",
    "CREATE CONSTRAINT article_title_unique IF NOT EXISTS FOR (a:Article) REQUIRE a.title IS UNIQUE;",
    "CREATE CONSTRAINT tag_name_unique IF NOT EXISTS FOR (t:Tag) REQUIRE t.name IS UNIQUE;",
    "CREATE CONSTRAINT category_name_unique IF NOT EXISTS FOR (c:Category) REQUIRE c.name IS UNIQUE;",
    "\n// === NODOS ==="
]

with db.get_session() as s:
    for r in s.run("MATCH (n) RETURN labels(n) AS lbls, properties(n) AS props"):
        lbl = ":" + ":".join(r["lbls"])
        props = ", ".join(f"{k}: {repr(v)}" for k, v in r["props"].items())
        lines.append(f"CREATE ({lbl} {{{props}}});")
    
    lines.append("\n// === RELACIONES ===")
    q_rels = """
    MATCH (a)-[rel]->(b)
    RETURN labels(a)[0] AS la, properties(a) AS pa,
           type(rel) AS rtype,
           labels(b)[0] AS lb, properties(b) AS pb
    """
    for r in s.run(q_rels):
        la, lb, rtype = r["la"], r["lb"], r["rtype"]
        pa = ", ".join(f"{k}: {repr(v)}" for k, v in r["pa"].items())
        pb = ", ".join(f"{k}: {repr(v)}" for k, v in r["pb"].items())
        lines.append(f"MATCH (a:{la} {{{pa}}}), (b:{lb} {{{pb}}}) MERGE (a)-[:{rtype}]->(b);")

with open("respaldo_blog.cypher", "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")

db.close()
print("Archivo respaldo_blog.cypher generado correctamente.")
