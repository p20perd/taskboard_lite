# TaskBoard Lite

Ατομική εργασία για το μάθημα **Διαχείριση Έργων Πληροφορικής**.

Το TaskBoard Lite είναι μια μικρή διαδικτυακή εφαρμογή προσωπικής διαχείρισης εργασιών. Ο χρήστης δημιουργεί boards και tasks, ενώ τα tasks οργανώνονται σε τρεις Scrum/Kanban στήλες: **To Do**, **In Progress**, **Done**.

## Τεχνολογίες

- Backend: Flask
- Database: SQLite
- Authentication: JWT
- Frontend: HTML, CSS, JavaScript
- Cache: απλή in-memory TTL cache στην εφαρμογή
- Tests: pytest

## Γρήγορη εκτέλεση χωρίς Docker

```bash
python -m venv .venv
source .venv/bin/activate  # σε Windows: .venv\Scripts\activate
pip install -r requirements.txt
python run.py
```

Άνοιξε browser στο:

```text
http://localhost:5000
```

## Εκτέλεση με Docker

```bash
docker compose up --build
```

## Demo χρήσης

1. Κάνε Register με username `demo` και password `demo`.
2. Δημιούργησε ένα board, π.χ. `Πτυχιακή`.
3. Πρόσθεσε tasks.
4. Μετακίνησε tasks ανάμεσα σε To Do, In Progress και Done.
5. Δες τα στατιστικά του board.

## Βασικά API Endpoints

| Method | Endpoint | Περιγραφή |
|---|---|---|
| POST | `/api/auth/register` | Εγγραφή χρήστη |
| POST | `/api/auth/login` | Σύνδεση και έκδοση JWT |
| GET | `/api/boards` | Λίστα boards χρήστη |
| POST | `/api/boards` | Δημιουργία board |
| GET | `/api/boards/<id>` | Board με tasks |
| PUT | `/api/boards/<id>` | Ενημέρωση board |
| DELETE | `/api/boards/<id>` | Διαγραφή board |
| POST | `/api/boards/<id>/tasks` | Δημιουργία task |
| PUT | `/api/tasks/<id>` | Ενημέρωση task |
| PATCH | `/api/tasks/<id>/move` | Μετακίνηση task σε άλλη στήλη |
| DELETE | `/api/tasks/<id>` | Διαγραφή task |
| GET | `/api/boards/<id>/stats` | Στατιστικά board |

## Παράδειγμα API κλήσης

```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"demo","password":"demo"}'
```

Το αποτέλεσμα περιέχει token. Για τα προστατευμένα endpoints περνάμε:

```text
Authorization: Bearer <token>
```

## Δομή φακέλων

```text
taskboard_lite/
  app/
    __init__.py       # Flask app και routes
    auth.py           # JWT helpers και auth decorator
    cache.py          # Simple TTL in-memory cache
    db.py             # SQLite schema και connection helpers
    templates/        # HTML frontend
    static/           # CSS και JavaScript
  tests/              # pytest tests
  docs/               # τεχνική έκθεση και σημειώσεις παρουσίασης
  run.py              # entry point
```

## Tests

```bash
pytest
```

## Σημεία παρουσίασης

- Το σύστημα χωρίζεται σε presentation layer, business/API layer και data layer.
- Η βάση έχει τρεις βασικούς πίνακες: users, boards, tasks.
- Το JWT προστατεύει τα προσωπικά δεδομένα κάθε χρήστη.
- Το cache μειώνει επαναλαμβανόμενα reads σε boards/tasks και ακυρώνεται όταν γίνεται αλλαγή.
- Το MVP καλύπτει CRUD, authentication, στατιστικά, validation και βασικό frontend demo.
