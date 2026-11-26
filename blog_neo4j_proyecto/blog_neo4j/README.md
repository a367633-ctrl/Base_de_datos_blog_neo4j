# Administrador de Blog en Neo4j (Python + CustomTkinter)

Aplicación de escritorio CRUD desarrollada en Python con CustomTkinter y Neo4j para administrar un blog completo basado en el modelo de grafo del proyecto.

## Estructura del Proyecto
- `config/database.py`: Conexión Singleton al driver oficial de Neo4j.
- `repositories/`: Consultas Cypher separadas por entidad (`users`, `articles`, `comments`, `tags`, `categories`).
- `scripts/seed_data.py`: Script para poblar la base de datos con registros iniciales.
- `main.py`: Interfaz gráfica completa en CustomTkinter con 6 pestañas y todos los botones CRUD.

## Instrucciones de Instalación y Ejecución
1. Configura tus credenciales de Neo4j en el archivo `.env`.
2. Instala las dependencias:
   ```bash
   pip install -r requirements.txt
   ```
3. (Opcional) Carga datos iniciales de prueba:
   ```bash
   python -m scripts.seed_data
   ```
4. Ejecuta la aplicación:
   ```bash
   python main.py
   ```
