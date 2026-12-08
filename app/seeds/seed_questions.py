from app.services.question_service import QuestionService

QUIZ_QUESTIONS = {
    'se1': [
        ('mcq', 'What does a functional requirement describe?', ['A quality like speed', 'Something the system shall do', 'The color of the interface', 'The database brand'], 1),
        ('mcq', 'Which document lists the requirements of a system?', ['SRS', 'CSS', 'API key', 'README only'], 0),
        ('mcq', 'Who is a stakeholder?', ['Only the developer', 'Anyone affected by the system', 'Only the tester', 'The compiler'], 1),
        ('tf', 'A use case describes how an actor reaches a goal.', 'True'),
        ('tf', 'Non-functional requirements describe quality such as performance and security.', 'True'),
    ],
    'se2': [
        ('mcq', 'In MVC, which part receives the request?', ['Model', 'View', 'Controller', 'Database'], 2),
        ('mcq', 'Which part of MVC holds the business rules?', ['Model', 'View', 'CSS', 'Browser'], 0),
        ('mcq', 'What does a UML sequence diagram show?', ['Messages over time', 'Table columns', 'Colors', 'File sizes'], 0),
        ('tf', 'A template should contain grading logic.', 'False'),
        ('tf', 'A layered architecture lets us test services without a browser.', 'True'),
    ],
    'oop1': [
        ('mcq', 'What is an object?', ['A blueprint', 'An instance of a class', 'A compiler', 'A header file'], 1),
        ('mcq', 'Which keyword is used to declare a class in C++?', ['class', 'func', 'object', 'module'], 0),
        ('mcq', 'What does a constructor do?', ['Deletes an object', 'Initializes a new object', 'Prints output', 'Closes a file'], 1),
        ('tf', 'Private members can be accessed from outside the class directly.', 'False'),
        ('tf', 'A class can have more than one constructor.', 'True'),
    ],
    'oop2': [
        ('mcq', 'Which concept lets a class reuse another class?', ['Inheritance', 'Recursion', 'Overflow', 'Looping'], 0),
        ('mcq', 'Which keyword makes a C++ function overridable?', ['static', 'virtual', 'const', 'inline'], 1),
        ('mcq', 'Polymorphism means...', ['One interface, many forms', 'Many files in one', 'Deleting objects', 'Copying memory'], 0),
        ('tf', 'A derived class can add new members.', 'True'),
        ('tf', 'An abstract class can be instantiated directly.', 'False'),
    ],
    'ds1': [
        ('mcq', 'What is the time to access an array element by index?', ['O(1)', 'O(n)', 'O(log n)', 'O(n^2)'], 0),
        ('mcq', 'Which structure uses nodes with pointers?', ['Array', 'Linked list', 'Matrix', 'String'], 1),
        ('mcq', 'Inserting at the head of a singly linked list takes...', ['O(1)', 'O(n)', 'O(n^2)', 'O(log n)'], 0),
        ('tf', 'A static array in C++ has a fixed size.', 'True'),
        ('tf', 'A linked list gives O(1) access by index.', 'False'),
    ],
    'ds2': [
        ('mcq', 'Which order does a stack follow?', ['FIFO', 'LIFO', 'Random', 'Sorted'], 1),
        ('mcq', 'Which order does a queue follow?', ['LIFO', 'FIFO', 'Random', 'Reverse'], 1),
        ('mcq', 'Which operation adds an item to a stack?', ['push', 'pop', 'peek', 'front'], 0),
        ('tf', 'A stack can be used to check balanced parentheses.', 'True'),
        ('tf', 'Dequeue removes the newest item of a queue.', 'False'),
    ],
    'db1': [
        ('mcq', 'Which command reads rows from a table?', ['SELECT', 'INSERT', 'DROP', 'ALTER'], 0),
        ('mcq', 'Which clause filters rows?', ['ORDER BY', 'WHERE', 'GROUP', 'LIMIT only'], 1),
        ('mcq', 'What does a primary key do?', ['Uniquely identifies a row', 'Sorts the table', 'Deletes duplicates', 'Encrypts data'], 0),
        ('tf', 'A foreign key points to a primary key in another table.', 'True'),
        ('tf', 'DELETE removes the whole table structure.', 'False'),
    ],
    'db2': [
        ('mcq', 'What is the goal of normalization?', ['Reduce redundancy', 'Increase redundancy', 'Hide tables', 'Speed up the network'], 0),
        ('mcq', 'First normal form requires...', ['Atomic values', 'No primary key', 'Only text columns', 'Two tables'], 0),
        ('mcq', 'A table is in 2NF if it is in 1NF and has no...', ['Partial dependency', 'Primary key', 'Index', 'Row'], 0),
        ('tf', 'Normalization always makes queries faster.', 'False'),
        ('tf', 'A repeated group of values in one cell breaks 1NF.', 'True'),
    ],
    'dm1': [
        ('mcq', 'What is the result of True AND False?', ['True', 'False', 'Null', 'Unknown'], 1),
        ('mcq', 'What is the size of the set {1, 2, 3, 3}?', ['4', '3', '2', '1'], 1),
        ('mcq', 'Which connective is the logical NOT?', ['Negation', 'Conjunction', 'Disjunction', 'Implication'], 0),
        ('tf', 'The empty set is a subset of every set.', 'True'),
        ('tf', 'The union of two sets contains only their common elements.', 'False'),
    ],
}


def seed_questions():
    for questions in QUIZ_QUESTIONS.values():
        for item in questions:
            if item[0] == 'mcq':
                QuestionService.save_mcq(None, item[1], '2', item[2], str(item[3]))
            else:
                QuestionService.save_true_false(None, item[1], '2', item[2])
