from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Student
from .forms import StudentRegistrationForm

# ==========================================
# 1. AUTHENTICATION (LOGIN & LOGOUT)
# ==========================================

def user_login(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        u = request.POST.get('username')
        p = request.POST.get('password')
        user = authenticate(request, username=u, password=p)
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password. Please try again.')

    return render(request, 'students/login.html')


def user_logout(request):
    logout(request)
    return redirect('login')


# ==========================================
# 2. DASHBOARD & INACTIVE STUDENTS
# ==========================================

@login_required(login_url='login')
def dashboard(request):
    active_count = Student.objects.filter(Q(is_deleted=False) | Q(is_deleted__isnull=True)).count()
    inactive_count = Student.objects.filter(is_deleted=True).count()
    total_courses = Student.objects.filter(Q(is_deleted=False) | Q(is_deleted__isnull=True)).values('course').distinct().count()

    context = {
        'total_students': active_count,
        'inactive_students_count': inactive_count,
        'total_courses': total_courses,
    }
    return render(request, 'students/dashboard.html', context)


@login_required(login_url='login')
def inactive_students(request):
    students = Student.objects.filter(is_deleted=True).order_by('-created_date')
    return render(request, 'students/inactive_students.html', {'students': students})


@login_required(login_url='login')
def restore_student(request, pk):
    student = get_object_or_404(Student, pk=pk)
    student.is_deleted = False
    student.save()
    return redirect('inactive_students')


# ==========================================
# 3. STUDENT REGISTRATION & ROSTER
# ==========================================

@login_required(login_url='login')
def register_student(request):
    remove_id = request.GET.get('remove_id')
    if remove_id:
        student = get_object_or_404(Student, pk=remove_id)
        student.is_deleted = True
        student.save()
        return redirect('register_student')

    restore_id = request.GET.get('restore_id')
    if restore_id:
        student = get_object_or_404(Student, pk=restore_id)
        student.is_deleted = False
        student.save()
        return redirect('register_student')

    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('student_list')
    else:
        form = StudentRegistrationForm()

    active_students = Student.objects.filter(Q(is_deleted=False) | Q(is_deleted__isnull=True)).order_by('-created_date')
    removed_students = Student.objects.filter(is_deleted=True).order_by('-created_date')

    return render(request, 'students/register.html', {
        'form': form,
        'active_students': active_students,
        'removed_students': removed_students,
    })


@login_required(login_url='login')
def student_list(request):
    students = Student.objects.filter(Q(is_deleted=False) | Q(is_deleted__isnull=True)).order_by('-created_date')
    return render(request, 'students/student_list.html', {'students': students})


@login_required(login_url='login')
def delete_student(request, pk):
    student = get_object_or_404(Student, pk=pk)
    student.is_deleted = True
    student.save()
    return redirect('student_list')


# ==========================================
# 4. INDIVIDUAL STUDENT PROFILE & IN-APP NOTES
# ==========================================

@login_required(login_url='login')
def student_detail(request, pk):
    student = get_object_or_404(Student, pk=pk)

    weekly_attendance = [
        {'week': 'Week 1', 'present': 5, 'absent': 0, 'total': 5},
        {'week': 'Week 2', 'present': 4, 'absent': 1, 'total': 5},
        {'week': 'Week 3', 'present': 5, 'absent': 0, 'total': 5},
        {'week': 'Week 4', 'present': 4, 'absent': 1, 'total': 5},
    ]

    total_presents = sum(w['present'] for w in weekly_attendance)
    total_absents = sum(w['absent'] for w in weekly_attendance)
    total_working_days = total_presents + total_absents
    attendance_percentage = round((total_presents / total_working_days) * 100, 1) if total_working_days > 0 else 0

    course_name = (student.course or "").strip().lower()

    if 'python' in course_name:
        test_results = [
            {'test_name': 'Assessment 1: Python Fundamentals & OOPs', 'date': 'Oct 12, 2026', 'marks': 46, 'max_marks': 50, 'status': 'Present'},
            {'test_name': 'Assessment 2: Data Structures & Algorithms in Python', 'date': 'Oct 20, 2026', 'marks': 44, 'max_marks': 50, 'status': 'Present'},
            {'test_name': 'Assessment 3: SQL, PostgreSQL & Django ORM', 'date': 'Oct 28, 2026', 'marks': 48, 'max_marks': 50, 'status': 'Present'},
            {'test_name': 'Assessment 4: Django REST Framework & Web APIs', 'date': 'Nov 04, 2026', 'marks': 47, 'max_marks': 50, 'status': 'Present'},
        ]
        materials = [
            {
                'id': 'mod1',
                'module': 'Module 1: Python Core & OOPs',
                'topic': 'Variables, Data Types, Functions, Classes, Inheritance & Decorators',
                'type': 'Core Study Guide',
                'key_topics': [
                    'Dynamic Typing & Built-in Data Structures (List, Tuple, Set, Dict)',
                    'Object-Oriented Programming: __init__, self, Inheritance, Polymorphism',
                    'Exception Handling using try, except, else, and finally blocks',
                    'List Comprehensions, Lambda Functions, and File I/O Operations'
                ],
                'code_example': '''class Student:
    def __init__(self, name, course):
        self.name = name
        self.course = course

    def display(self):
        return f"{self.name} is enrolled in {self.course}"'''
            },
            {
                'id': 'mod2',
                'module': 'Module 2: Django Web Framework',
                'topic': 'MVT Architecture, URL Routing, Templates, Models & Admin Panel',
                'type': 'Backend Architecture',
                'key_topics': [
                    'MVT Pattern: Model (Database), View (Business Logic), Template (UI)',
                    'Creating Database Models & Running makemigrations / migrate',
                    'URL Dispatching with path() and dynamic parameters <int:pk>',
                    'Django Template Language (DTL): {% for %}, {% if %}, and {{ variables }}'
                ],
                'code_example': '''from django.db import models

class Course(models.Model):
    title = models.CharField(max_length=100)
    duration_weeks = models.IntegerField(default=12)'''
            },
            {
                'id': 'mod3',
                'module': 'Module 3: Relational Databases & SQL',
                'topic': 'SELECT, INSERT, UPDATE, Joins, Group By, Indexes & Primary Keys',
                'type': 'Database Notes',
                'key_topics': [
                    'CRUD Queries: SELECT, INSERT INTO, UPDATE, and DELETE',
                    'Filtering & Sorting: WHERE, ORDER BY, LIMIT, and LIKE operators',
                    'Table Relationships: Primary Keys, Foreign Keys, INNER & LEFT JOIN',
                    'Aggregation Functions: COUNT(), SUM(), AVG(), GROUP BY, and HAVING'
                ],
                'code_example': '''SELECT s.name, COUNT(a.id) AS total_presents
FROM students s
INNER JOIN attendance a ON s.id = a.student_id
GROUP BY s.name;'''
            },
        ]
    elif 'java' in course_name:
        test_results = [
            {'test_name': 'Assessment 1: Core Java & OOPs', 'date': 'Oct 12, 2026', 'marks': 45, 'max_marks': 50, 'status': 'Present'},
            {'test_name': 'Assessment 2: Data Structures & Collections', 'date': 'Oct 20, 2026', 'marks': 42, 'max_marks': 50, 'status': 'Present'},
            {'test_name': 'Assessment 3: SQL & Database Queries', 'date': 'Oct 28, 2026', 'marks': 48, 'max_marks': 50, 'status': 'Present'},
            {'test_name': 'Assessment 4: Spring Boot REST APIs', 'date': 'Nov 04, 2026', 'marks': 46, 'max_marks': 50, 'status': 'Present'},
        ]
        materials = [
            {
                'id': 'mod1',
                'module': 'Module 1: Core Java & OOP Concepts',
                'topic': 'Classes, Objects, Inheritance, Interfaces, Polymorphism & Exceptions',
                'type': 'Core Java Notes',
                'key_topics': [
                    'JVM, JRE, and JDK Architecture & Platform Independence',
                    '4 Pillars of OOP: Encapsulation, Inheritance, Polymorphism, Abstraction',
                    'Abstract Classes vs Interfaces & Java 8 Lambda Expressions',
                    'Checked vs Unchecked Exceptions (try-catch-finally, throw, throws)'
                ],
                'code_example': '''public class Student {
    private String name;
    public Student(String name) { this.name = name; }
    public void showInfo() { System.out.println(this.name); }
}'''
            },
            {
                'id': 'mod2',
                'module': 'Module 2: Spring Boot & REST APIs',
                'topic': 'Dependency Injection, Spring MVC, Spring Data JPA & Security',
                'type': 'Enterprise Backend',
                'key_topics': [
                    'Spring Boot Auto-Configuration & Dependency Injection (@Autowired)',
                    'Building REST Controllers with @RestController and @GetMapping',
                    'Database Persistence with Spring Data JPA Repositories'
                ],
                'code_example': '''@RestController
@RequestMapping("/api/students")
public class StudentController {
    @GetMapping
    public List<String> getAll() { return List.of("Harshitha"); }
}'''
            },
        ]
    else:
        test_results = [
            {'test_name': 'Assessment 1: Relational Concepts & SQL Syntax', 'date': 'Oct 12, 2026', 'marks': 47, 'max_marks': 50, 'status': 'Present'},
            {'test_name': 'Assessment 2: Complex Joins & Aggregations', 'date': 'Oct 20, 2026', 'marks': 45, 'max_marks': 50, 'status': 'Present'},
            {'test_name': 'Assessment 3: Indexes, Triggers & Views', 'date': 'Oct 28, 2026', 'marks': 49, 'max_marks': 50, 'status': 'Present'},
            {'test_name': 'Assessment 4: Database Normalization & Security', 'date': 'Nov 04, 2026', 'marks': 48, 'max_marks': 50, 'status': 'Present'},
        ]
        materials = [
            {
                'id': 'mod1',
                'module': 'Module 1: Relational Database Foundations',
                'topic': 'RDBMS Concepts, Tables, Data Types, Constraints & Normalization',
                'type': 'Database Core',
                'key_topics': [
                    'DDL Commands: CREATE, ALTER, DROP, and TRUNCATE',
                    'Constraints: PRIMARY KEY, FOREIGN KEY, NOT NULL, UNIQUE',
                    'Database Normalization: 1NF, 2NF, 3NF to eliminate redundancy'
                ],
                'code_example': '''CREATE TABLE courses (
    course_id INT PRIMARY KEY,
    course_name VARCHAR(100) UNIQUE NOT NULL
);'''
            },
            {
                'id': 'mod2',
                'module': 'Module 2: SQL Querying & Table Joins',
                'topic': 'INNER JOIN, LEFT JOIN, RIGHT JOIN, GROUP BY & Subqueries',
                'type': 'Querying Guide',
                'key_topics': [
                    'Combining Tables with INNER, LEFT, and RIGHT JOINS',
                    'Grouping Data with GROUP BY and Filtering with HAVING'
                ],
                'code_example': '''SELECT course, COUNT(*) AS total
FROM students WHERE is_deleted = 0 GROUP BY course;'''
            },
        ]

    tests_attended = len([t for t in test_results if t['status'] == 'Present'])
    total_score = sum(t['marks'] for t in test_results)
    total_max_score = sum(t['max_marks'] for t in test_results)
    test_percentage = round((total_score / total_max_score) * 100, 1) if total_max_score > 0 else 0

    return render(request, 'students/student_detail.html', {
        'student': student,
        'weekly_attendance': weekly_attendance,
        'total_presents': total_presents,
        'total_absents': total_absents,
        'total_working_days': total_working_days,
        'attendance_percentage': attendance_percentage,
        'test_results': test_results,
        'tests_attended': tests_attended,
        'test_percentage': test_percentage,
        'materials': materials,
    })


# ==========================================
# 5. MANAGE COURSES (TOPICS, CODE & PDF)
# ==========================================

@login_required(login_url='login')
def manage_courses(request):
    active_students = Student.objects.filter(Q(is_deleted=False) | Q(is_deleted__isnull=True)).order_by('-created_date')

    python_students = active_students.filter(course__icontains='python')
    java_students = active_students.filter(course__icontains='java')
    sql_students = active_students.filter(course__icontains='sql')

    course_data = [
        {
            'id': 'course_python',
            'name': 'Python Full Stack Development',
            'code': 'PFS-101',
            'badge_color': 'bg-blue-50 text-blue-700 border-blue-200',
            'duration': '16 Weeks',
            'description': 'End-to-end web development using Python, Django MVT architecture, REST APIs, relational databases, and React frontends.',
            'students': python_students,
            'students_count': python_students.count(),
            'modules': [
                {
                    'title': '1. Python Core & Object-Oriented Programming',
                    'explanation': 'Covers Python syntax, dynamic typing, built-in data structures (Lists, Dictionaries, Sets, Tuples), functions, decorators, file handling, and OOP pillars.',
                    'example': '''class Student:
    def __init__(self, name, marks):
        self.name = name
        self.marks = marks'''
                },
                {
                    'title': '2. Django Web Framework & ORM',
                    'explanation': 'Teaches the Model-View-Template (MVT) pattern, URL routing, database migrations, Django ORM queries, and user authentication.',
                    'example': '''def active_roster(request):
    students = Student.objects.filter(is_deleted=False)
    return render(request, 'students/list.html', {'students': students})'''
                },
                {
                    'title': '3. Relational Databases & SQL Integration',
                    'explanation': 'Focuses on database schema design, Primary/Foreign keys, CRUD SQL commands, and multi-table JOINs.',
                    'example': '''SELECT course, COUNT(*) AS enrolled_count
FROM students_student WHERE is_deleted = 0 GROUP BY course;'''
                },
            ],
        },
        {
            'id': 'course_java',
            'name': 'Java Full Stack Development',
            'code': 'JFS-102',
            'badge_color': 'bg-emerald-50 text-emerald-700 border-emerald-200',
            'duration': '18 Weeks',
            'description': 'Enterprise software engineering with Core Java, Collections, Spring Boot REST microservices, Hibernate JPA, and React integration.',
            'students': java_students,
            'students_count': java_students.count(),
            'modules': [
                {
                    'title': '1. Core Java & OOP Architecture',
                    'explanation': 'Explains JVM/JDK internals, strong typing, Encapsulation, Inheritance, Interfaces, Abstract classes, and Exception handling.',
                    'example': '''public class Course {
    private String courseName;
    public Course(String name) { this.courseName = name; }
}'''
                },
                {
                    'title': '2. Java Collections & Stream API',
                    'explanation': 'Covers dynamic data storage using ArrayList, HashMap, HashSet, and functional data processing using Java 8 Streams.',
                    'example': '''List<String> names = List.of("Harshitha", "Lalitha");
names.stream().filter(n -> n.startsWith("H")).forEach(System.out::println);'''
                },
                {
                    'title': '3. Spring Boot & RESTful Microservices',
                    'explanation': 'Teaches Dependency Injection, Spring Boot auto-configuration, and building REST APIs with @RestController.',
                    'example': '''@RestController
@RequestMapping("/api/courses")
public class CourseController { }'''
                },
            ],
        },
        {
            'id': 'course_mysql',
            'name': 'MySQL & Database Engineering',
            'code': 'DB-103',
            'badge_color': 'bg-purple-50 text-purple-700 border-purple-200',
            'duration': '8 Weeks',
            'description': 'Comprehensive relational database administration, normalization, complex analytical joins, indexing, views, and stored procedures.',
            'students': sql_students,
            'students_count': sql_students.count(),
            'modules': [
                {
                    'title': '1. Relational Schema Design & Normalization',
                    'explanation': 'Covers DDL commands (CREATE, ALTER, DROP), constraints (PRIMARY KEY, FOREIGN KEY), and 1NF/2NF/3NF normalization rules.',
                    'example': '''CREATE TABLE enrollments (
    id INT PRIMARY KEY AUTO_INCREMENT,
    student_id INT NOT NULL
);'''
                },
                {
                    'title': '2. Complex Joins, Subqueries & Aggregations',
                    'explanation': 'Teaches combining normalized tables using INNER JOIN, LEFT JOIN, and grouping metrics with GROUP BY and HAVING.',
                    'example': '''SELECT s.name, e.course_code FROM students s
INNER JOIN enrollments e ON s.id = e.student_id;'''
                },
                {
                    'title': '3. Views, Stored Procedures & Triggers',
                    'explanation': 'Covers creating virtual reporting tables with CREATE VIEW and automating audits via Triggers.',
                    'example': '''CREATE VIEW active_student_summary AS
SELECT id, name, email, course FROM students WHERE is_deleted = 0;'''
                },
            ],
        },
    ]

    context = {
        'courses': course_data,
        'total_active': active_students.count(),
    }
    return render(request, 'students/manage_courses.html', context)