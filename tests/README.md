# Pruebas

Se ejecutan con `pytest` desde la raíz del repositorio, sin base de datos ni red.

- `domain/`: objetos de valor, entidades y servicios de dominio.
- `application/`: una prueba por cada poscondición (`pcN`) y extensión (`eN`) de los
  tres contratos de `docs/contratos.md`, con adaptadores en memoria, espías y reloj falso.
- `infrastructure/`: adaptadores en memoria y su conformidad con los puertos.
- `arquitectura/`: las dos funciones de aptitud (regla de dependencia entre capas y
  dominio sin red, archivos ni reloj real), con sus pruebas de violación plantada.
- `test_demo.py`: prueba de humo de los tres casos integrados en `demo.py`.
