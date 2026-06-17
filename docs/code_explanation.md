# Εξήγηση κώδικα για παρουσίαση

## `run.py`
Είναι το entry point. Κάνει import τη `create_app()` από το package `app` και ξεκινά τον Flask server στο port 5000.

## `app/__init__.py`
Είναι το βασικό αρχείο της εφαρμογής. Εκεί δημιουργείται το Flask app, αρχικοποιείται η βάση, δημιουργείται η cache και δηλώνονται όλα τα API endpoints.

Σημαντικά σημεία:

- `create_app(test_config=None)`: factory function για να μπορεί η εφαρμογή να τρέχει και σε test περιβάλλον.
- `@app.post('/api/auth/register')`: εγγραφή χρήστη.
- `@app.post('/api/auth/login')`: σύνδεση χρήστη.
- `@require_auth`: decorator που προστατεύει endpoints.
- `list_boards`, `create_board`, `get_board`: λειτουργίες για boards.
- `create_task`, `update_task`, `move_task`, `delete_task`: λειτουργίες για tasks.
- `board_stats`: επιστρέφει πόσα tasks υπάρχουν ανά κατάσταση.

## `app/db.py`
Περιέχει τη σύνδεση με SQLite και τη δημιουργία του schema. Η `init_db()` δημιουργεί τους πίνακες `users`, `boards`, `tasks` και τα indexes.

## `app/auth.py`
Περιέχει τη λογική του JWT:

- `create_token()`: δημιουργεί token μετά από login/register.
- `decode_token()`: αποκωδικοποιεί token.
- `require_auth()`: ελέγχει αν το request έχει σωστό Bearer token.

## `app/cache.py`
Η `SimpleTTLCache` είναι μια μικρή cache με χρόνο λήξης. Χρησιμοποιείται για να μη γίνονται συνέχεια ίδια SELECT queries στη βάση.

## `templates/index.html`
Η βασική σελίδα του frontend. Έχει φόρμα login/register, φόρμα δημιουργίας board, φόρμα δημιουργίας task και τις τρεις Kanban στήλες.

## `static/app.js`
Είναι η λογική του frontend. Κάνει fetch requests προς το API, αποθηκεύει το JWT στο localStorage και ενημερώνει δυναμικά το board.

## `static/style.css`
Περιέχει το styling της εφαρμογής: cards, buttons, columns, tasks και responsive layout.

## `tests/test_api.py`
Περιέχει δύο βασικά tests. Το πρώτο ελέγχει ολόκληρη τη ροή register -> create board -> create task -> move task -> stats. Το δεύτερο ελέγχει ότι protected endpoint χωρίς token επιστρέφει 401.
