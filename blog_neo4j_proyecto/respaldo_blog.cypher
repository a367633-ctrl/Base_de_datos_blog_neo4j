// === CONSTRAINTS ===
CREATE CONSTRAINT user_email_unique IF NOT EXISTS FOR (u:User) REQUIRE u.email IS UNIQUE;
CREATE CONSTRAINT article_title_unique IF NOT EXISTS FOR (a:Article) REQUIRE a.title IS UNIQUE;
CREATE CONSTRAINT tag_name_unique IF NOT EXISTS FOR (t:Tag) REQUIRE t.name IS UNIQUE;
CREATE CONSTRAINT category_name_unique IF NOT EXISTS FOR (c:Category) REQUIRE c.name IS UNIQUE;

// === NODOS ===
CREATE (:User {name: 'Ana López', email: 'ana@blog.com'});
CREATE (:User {name: 'Carlos Ruiz', email: 'carlos@blog.com'});
CREATE (:Article {date: '2026-11-26', text: 'Modelado de grafos con Cypher.', title: 'Introducción a Neo4j'});
CREATE (:Article {date: '2026-11-26', text: 'Uso del driver oficial de Neo4j.', title: 'Python y Bases de Datos'});
CREATE (:Tag {name: 'Neo4j', url: '/tags/neo4j'});
CREATE (:Tag {name: 'Python', url: '/tags/python'});
CREATE (:Category {name: 'Bases de Datos', url: '/categories/bases-de-datos'});
CREATE (:Category {name: 'Programación', url: '/categories/programacion'});
CREATE (:Comment {name: 'Gran artículo introductorio', url: '/comments/gran-articulo'});
CREATE (:Comment {name: 'Muy claro el ejemplo', url: '/comments/muy-claro'});
CREATE (:User {name: 'carlos ubaldo', email: 'a367633@uach.mx'});
CREATE (:Article {date: '2026-11-28', text: 'LuaProgramacionHibrida', title: 'Lua'});
CREATE (:Comment {name: 'ubaldo', url: '/comments/todo en orden'});
CREATE (:Tag {name: 'Lenguajes', url: '/tags/Lua'});

// === RELACIONES ===
MATCH (a:User {name: 'Ana López', email: 'ana@blog.com'}), (b:Article {date: '2026-11-26', text: 'Modelado de grafos con Cypher.', title: 'Introducción a Neo4j'}) MERGE (a)-[:WROTE]->(b);
MATCH (a:User {name: 'Carlos Ruiz', email: 'carlos@blog.com'}), (b:Article {date: '2026-11-26', text: 'Uso del driver oficial de Neo4j.', title: 'Python y Bases de Datos'}) MERGE (a)-[:WROTE]->(b);
MATCH (a:Article {date: '2026-11-26', text: 'Modelado de grafos con Cypher.', title: 'Introducción a Neo4j'}), (b:Tag {name: 'Neo4j', url: '/tags/neo4j'}) MERGE (a)-[:TAGGED_WITH]->(b);
MATCH (a:Article {date: '2026-11-26', text: 'Uso del driver oficial de Neo4j.', title: 'Python y Bases de Datos'}), (b:Tag {name: 'Neo4j', url: '/tags/neo4j'}) MERGE (a)-[:TAGGED_WITH]->(b);
MATCH (a:Article {date: '2026-11-26', text: 'Uso del driver oficial de Neo4j.', title: 'Python y Bases de Datos'}), (b:Tag {name: 'Python', url: '/tags/python'}) MERGE (a)-[:TAGGED_WITH]->(b);
MATCH (a:Article {date: '2026-11-26', text: 'Modelado de grafos con Cypher.', title: 'Introducción a Neo4j'}), (b:Category {name: 'Bases de Datos', url: '/categories/bases-de-datos'}) MERGE (a)-[:IN_CATEGORY]->(b);
MATCH (a:Article {date: '2026-11-26', text: 'Uso del driver oficial de Neo4j.', title: 'Python y Bases de Datos'}), (b:Category {name: 'Programación', url: '/categories/programacion'}) MERGE (a)-[:IN_CATEGORY]->(b);
MATCH (a:User {name: 'Carlos Ruiz', email: 'carlos@blog.com'}), (b:Comment {name: 'Gran artículo introductorio', url: '/comments/gran-articulo'}) MERGE (a)-[:POSTED]->(b);
MATCH (a:Article {date: '2026-11-26', text: 'Modelado de grafos con Cypher.', title: 'Introducción a Neo4j'}), (b:Comment {name: 'Gran artículo introductorio', url: '/comments/gran-articulo'}) MERGE (a)-[:HAS_COMMENT]->(b);
MATCH (a:User {name: 'Ana López', email: 'ana@blog.com'}), (b:Comment {name: 'Muy claro el ejemplo', url: '/comments/muy-claro'}) MERGE (a)-[:POSTED]->(b);
MATCH (a:Article {date: '2026-11-26', text: 'Uso del driver oficial de Neo4j.', title: 'Python y Bases de Datos'}), (b:Comment {name: 'Muy claro el ejemplo', url: '/comments/muy-claro'}) MERGE (a)-[:HAS_COMMENT]->(b);
MATCH (a:User {name: 'carlos ubaldo', email: 'a367633@uach.mx'}), (b:Article {date: '2026-11-28', text: 'LuaProgramacionHibrida', title: 'Lua'}) MERGE (a)-[:WROTE]->(b);
MATCH (a:User {name: 'Carlos Ruiz', email: 'carlos@blog.com'}), (b:Comment {name: 'ubaldo', url: '/comments/todo en orden'}) MERGE (a)-[:POSTED]->(b);
MATCH (a:Article {date: '2026-11-28', text: 'LuaProgramacionHibrida', title: 'Lua'}), (b:Comment {name: 'ubaldo', url: '/comments/todo en orden'}) MERGE (a)-[:HAS_COMMENT]->(b);
MATCH (a:Article {date: '2026-11-28', text: 'LuaProgramacionHibrida', title: 'Lua'}), (b:Tag {name: 'Lenguajes', url: '/tags/Lua'}) MERGE (a)-[:TAGGED_WITH]->(b);
MATCH (a:Article {date: '2026-11-28', text: 'LuaProgramacionHibrida', title: 'Lua'}), (b:Category {name: 'Bases de Datos', url: '/categories/bases-de-datos'}) MERGE (a)-[:IN_CATEGORY]->(b);
MATCH (a:Article {date: '2026-11-28', text: 'LuaProgramacionHibrida', title: 'Lua'}), (b:Category {name: 'Programación', url: '/categories/programacion'}) MERGE (a)-[:IN_CATEGORY]->(b);
