# Σημειώσεις παρουσίασης - TaskBoard Lite

## 1. Ιδέα εφαρμογής
Η εργασία είναι ένα προσωπικό εργαλείο διαχείρισης εργασιών. Ο χρήστης φτιάχνει boards και μέσα σε κάθε board προσθέτει tasks. Τα tasks οργανώνονται σε τρεις στήλες: To Do, In Progress και Done, όπως σε ένα απλό Scrum/Kanban board.

## 2. Γιατί επέλεξα Flask + SQLite
Η επιλογή έγινε για να κρατηθεί το scope μικρό και καθαρό. Το Flask επιτρέπει γρήγορη υλοποίηση REST API, ενώ η SQLite είναι αρκετή για ατομική εργασία και δεν χρειάζεται ξεχωριστό database server.

## 3. Αρχιτεκτονική
Η εφαρμογή έχει τρία επίπεδα:

- Presentation layer: HTML, CSS και JavaScript.
- Business/API layer: Flask routes, validation, authentication, cache invalidation.
- Data layer: SQLite database με πίνακες users, boards και tasks.

## 4. Βάση δεδομένων
Οι βασικοί πίνακες είναι:

- users: αποθηκεύει username και password hash.
- boards: κάθε board ανήκει σε έναν χρήστη.
- tasks: κάθε task ανήκει σε ένα board και έχει status, priority και position.

Υπάρχουν indexes στα συχνά queries, όπως boards ανά χρήστη και tasks ανά board/status.

## 5. Authentication
Μετά από login/register δημιουργείται JWT token. Το frontend το κρατά στο localStorage και το στέλνει στα protected API endpoints με Authorization Bearer header.

## 6. REST API
Τα endpoints καλύπτουν:

- register/login,
- CRUD σε boards,
- CRUD και move σε tasks,
- stats endpoint για σύνολα ανά status.

## 7. Cache
Υπάρχει SimpleTTLCache σε επίπεδο εφαρμογής. Κρατά προσωρινά αποτελέσματα για boards και board details. Όταν αλλάζει board ή task, γίνεται invalidate στα σχετικά keys ώστε να μη γυρίσουν παλιά δεδομένα.

## 8. Demo flow
Για παρουσίαση:

1. Register ή login.
2. Δημιουργία board.
3. Προσθήκη tasks.
4. Μετακίνηση task από To Do σε In Progress και Done.
5. Εμφάνιση στατιστικών.

## 9. Τι θα έλεγα για επεκτάσεις
Μελλοντικά μπορούν να προστεθούν drag-and-drop με @dnd-kit, πολλαπλοί χρήστες ανά board, due dates, comments, πραγματικό deployment και Redis cache.

## 10. Βασική εξήγηση κώδικα
- `run.py`: ξεκινά την εφαρμογή.
- `app/__init__.py`: έχει το Flask app και όλα τα routes.
- `app/db.py`: δημιουργεί τη σύνδεση SQLite και το schema.
- `app/auth.py`: δημιουργεί και ελέγχει JWT tokens.
- `app/cache.py`: υλοποιεί την απλή TTL cache.
- `templates/index.html`: βασική σελίδα εφαρμογής.
- `static/app.js`: καλεί το API και ενημερώνει το UI.
- `tests/test_api.py`: ελέγχει βασική ροή register, board, task, move, stats.
