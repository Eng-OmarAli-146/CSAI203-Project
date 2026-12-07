from app.extensions import db
from app.models.chapter import Chapter
from app.models.course import Course
from app.models.learning_resource import LearningResource
from app.models.topic import Topic

CONTENT = {
    'Introduction to Software Engineering': [
        ('Requirements Engineering', [
            ('Functional requirements', 'A functional requirement describes something the system shall do, for example: the system shall let a Student log in.',
             [('IEEE 29148 overview', 'https://en.wikipedia.org/wiki/ISO/IEC/IEEE_29148')]),
            ('Use cases', 'A use case describes how an actor reaches a goal with the system. It has a main flow and extensions.', []),
        ]),
        ('Software Design', [
            ('The MVC pattern', 'Model = data and rules, View = pages, Controller = request handling.',
             [('Flask documentation', 'https://flask.palletsprojects.com/')]),
            ('UML diagrams', 'Class, sequence and use case diagrams describe a system from different angles.',
             [('UML on Wikipedia', 'https://en.wikipedia.org/wiki/Unified_Modeling_Language')]),
        ]),
        ('Testing', [
            ('Unit testing', 'A unit test checks one small part of the code, such as one service method.',
             [('pytest documentation', 'https://docs.pytest.org/')]),
            ('Acceptance testing', 'Acceptance tests check that the requirements are really met.', []),
        ]),
    ],
    'Object-Oriented Programming': [
        ('Classes and Objects', [
            ('What is a class?', 'A class is a blueprint for objects. It groups data members and member functions.',
             [('C++ classes reference', 'https://en.cppreference.com/w/cpp/language/classes')]),
            ('Constructors and destructors', 'A constructor initializes a new object. A destructor cleans up when the object ends.', []),
        ]),
        ('Inheritance', [
            ('Base and derived classes', 'A derived class reuses and extends the members of a base class.',
             [('Derived classes', 'https://en.cppreference.com/w/cpp/language/derived_class')]),
            ('Polymorphism', 'A virtual function lets the program choose the right version at run time.', []),
        ]),
        ('Templates and the STL', [
            ('Function templates', 'Templates let one function work with many data types.', []),
            ('Vectors and maps', 'The STL gives ready containers such as vector and map.',
             [('C++ containers', 'https://en.cppreference.com/w/cpp/container')]),
        ]),
    ],
    'Data Structures': [
        ('Linear Structures', [
            ('Arrays', 'An array stores elements next to each other, so access by index is O(1).', []),
            ('Linked lists', 'A linked list stores nodes connected with pointers.',
             [('Linked list', 'https://en.wikipedia.org/wiki/Linked_list')]),
        ]),
        ('Stacks and Queues', [
            ('Stack (LIFO)', 'The last element pushed is the first one popped.', []),
            ('Queue (FIFO)', 'The first element enqueued is the first one dequeued.', []),
        ]),
        ('Trees', [
            ('Binary trees', 'Each node has at most two children: left and right.',
             [('Binary tree', 'https://en.wikipedia.org/wiki/Binary_tree')]),
            ('Traversals', 'Inorder, preorder and postorder visit the nodes in different orders.', []),
        ]),
    ],
    'Database Systems': [
        ('Relational Model', [
            ('Tables and keys', 'A table has rows and columns; a primary key identifies each row.',
             [('SQLite documentation', 'https://www.sqlite.org/docs.html')]),
            ('ER diagrams', 'An ER diagram shows entities and the relationships between them.', []),
        ]),
        ('SQL', [
            ('SELECT queries', 'SELECT reads rows; WHERE filters them; ORDER BY sorts them.',
             [('SQL overview', 'https://en.wikipedia.org/wiki/SQL')]),
            ('Joins', 'A join combines rows of two tables that share a key.', []),
        ]),
        ('Normalization', [
            ('Normal forms', '1NF, 2NF and 3NF remove repeated data and bad dependencies.', []),
            ('Transactions', 'A transaction groups operations so they all succeed or all fail.', []),
        ]),
    ],
    'Discrete Mathematics': [
        ('Logic', [
            ('Propositions', 'A proposition is a statement that is either true or false.', []),
            ('Truth tables', 'A truth table lists the result of a formula for every input.', []),
        ]),
        ('Sets', [
            ('Set operations', 'Union, intersection and difference combine sets.', []),
            ('Relations and functions', 'A function maps each input to exactly one output.', []),
        ]),
        ('Counting', [
            ('Permutations', 'A permutation is an ordered arrangement of items.', []),
            ('Combinations', 'A combination ignores the order of the chosen items.', []),
        ]),
    ],
    'Digital Logic Design (archived)': [
        ('Number Systems', [
            ('Binary and hexadecimal', 'Computers use base 2; hexadecimal is a short way to write binary.', []),
            ('Logic gates', 'AND, OR and NOT gates build every digital circuit.', []),
        ]),
    ],
}


def seed_content():
    for course_title, chapters in CONTENT.items():
        course = Course.query.filter_by(title=course_title).first()
        for chapter_number, (chapter_title, topics) in enumerate(chapters, start=1):
            chapter = Chapter(course=course, title=chapter_title, display_order=chapter_number)
            db.session.add(chapter)
            for topic_number, (topic_title, text, resources) in enumerate(topics, start=1):
                topic = Topic(chapter=chapter, title=topic_title, content=text, display_order=topic_number)
                db.session.add(topic)
                for resource_title, url in resources:
                    db.session.add(LearningResource(topic=topic, title=resource_title,
                                                    resource_type='URL', location=url))
    db.session.commit()
