"""Create a review-only supplement using the team's original Phase 3 PDF.

Original pages are preserved and labelled as historical where corrections apply;
new pages use a similar Helvetica/slate/blue style. Not a final submission.
Requires PyMuPDF; no network access or change to the original is required.
"""
from pathlib import Path
import pymupdf as fitz

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / 'CSAI203_Phase3_Design_Document_Flask.pdf'
OUTPUT = ROOT / 'docs/drafts/PHASE3_DESIGN_UPDATED_REVIEW.pdf'
INK = (30/255, 41/255, 59/255)
SLATE = (51/255, 65/255, 85/255)
BLUE = (37/255, 99/255, 235/255)
MUTED = (100/255, 116/255, 139/255)
PALE = (241/255, 245/255, 249/255)
WHITE = (1, 1, 1)
RED = (0.65, 0.12, 0.12)


def text(page, rect, value, size=9, color=SLATE, font='helv', align=0):
    result = page.insert_textbox(fitz.Rect(*rect), value, fontsize=size, fontname=font,
                                 color=color, align=align, lineheight=1.15)
    if result < 0:
        raise RuntimeError(f'Text does not fit: {value[:70]!r} in {rect}')


def header(page, page_number):
    text(page, (57, 798, 470, 815),
         'CSAI 203  |  Online Quiz & Learning Management System  |  Phase 3 Design Document',
         size=8, color=MUTED)
    text(page, (492, 798, 539, 815), f'Page {page_number}', size=8, color=MUTED, align=2)
    text(page, (57, 38, 539, 51), 'REVIEW COPY - TEAM / INSTRUCTOR VALIDATION REQUIRED',
         size=7.3, color=RED, font='hebo', align=2)


def box(page, x, y, width, title, rows):
    height = 25 + 12 * len(rows)
    page.draw_rect(fitz.Rect(x, y, x+width, y+height), color=(.78,.82,.88), fill=PALE, width=.7)
    page.draw_rect(fitz.Rect(x, y, x+width, y+22), color=INK, fill=INK)
    text(page, (x+5, y+4, x+width-4, y+19), title, 8.2, WHITE, 'hebo')
    for n, row in enumerate(rows):
        text(page, (x+4, y+25+n*12, x+width-3, y+37+n*12), row, 5.7)
    return height


def band(page, y, title, description):
    page.draw_rect(fitz.Rect(62,y,533,y+20), color=INK, fill=INK)
    text(page, (69,y+3,526,y+17), title, 9, WHITE, 'hebo')
    text(page, (69,y+26,526,y+69), description, 9.2)


def main():
    original = fitz.open(SOURCE)
    if len(original) != 18:
        raise RuntimeError('Unexpected original page count')
    # Keep the original 18 pages and original drawings intact; flag where
    # historical drawings differ from the current implementation.
    for i in (7, 8, 9, 10, 11, 12, 14, 16):
        page = original[i]
        text(page, (58, 35, 539, 48),
             'HISTORICAL DIAGRAM / WIREFRAME - SEE CURRENT-CODE NOTES ON PAGES 19-20',
             6.7, RED, 'hebo', align=2)
    cover = original[0]
    text(cover, (59, 752, 535, 775), 'UPDATED REVIEW COPY - NOT AN APPROVED SUBMISSION',
         9, RED, 'hebo', align=1)
    contents = original[1]
    text(contents, (63, 559, 500, 575), '6. Current MVC Design Review', 10, INK, 'hebo')
    text(contents, (490, 559, 533, 575), '19', 10, INK, align=2)
    text(contents, (75, 578, 500, 594), '6.2 Current-code Corrections', 9.5, SLATE)
    text(contents, (490, 578, 533, 594), '20', 9.5, SLATE, align=2)

    page = original.new_page(width=595.2756, height=841.8898)
    header(page, 19)
    text(page, (63, 62, 530, 91), '6. Current MVC Design Review', 17, INK, 'hebo')
    text(page, (63, 94, 530, 132),
         'Supplement to the historical diagrams on pages 8-17. Blueprint boxes group actual functions; '
         'templates are files, not Python classes. The diagram illustrates selected flows only.', 10.4)
    text(page, (63, 138, 530, 156), '6.1 Selected view, controller, service and data access flows', 11, BLUE, 'hebo')
    # Five aligned columns; arrows indicate dependency/call direction, not a
    # claim that every row calls every component in the adjacent column.
    columns = [
        (63, 'VIEWS / JINJA', ['login.html', 'admin/quiz_builder.html', 'student/quiz_attempt.html']),
        (158, 'CONTROLLERS', ['auth_bp.login()', 'quiz_bp.quiz_new()', 'attempt_bp.start()', 'attempt_bp.submit()']),
        (253, 'SERVICES', ['AuthService.login()', 'QuizService.save_quiz()', 'AttemptService.start_quiz()', 'AttemptService.submit()', 'GradingService.finalize()']),
        (348, 'REPOSITORIES', ['UserRepository', 'QuizRepository', 'AttemptRepository', 'QuestionRepository']),
        (443, 'MODELS / DATA', ['User / UserSession', 'Quiz / QuizQuestion', 'QuizAttempt', 'StudentAnswer', 'Question / Option'])]
    for x, title, rows in columns:
        box(page, x, 168, 89, title, rows)
    for x in (152,247,342,437):
        page.draw_line(fitz.Point(x+1,225), fitz.Point(x+5,225), color=BLUE, width=1)
        page.draw_line(fitz.Point(x+3,223), fitz.Point(x+5,225), color=BLUE, width=1)
        page.draw_line(fitz.Point(x+3,227), fitz.Point(x+5,225), color=BLUE, width=1)
    text(page, (63, 267, 530, 305),
         'Dependencies shown left to right are illustrative. For actual methods and calls, see '
         'app/blueprints/, app/services/ and app/repositories/. UML details require team review.', 9.2)
    band(page, 310, 'Login',
         'auth_bp.login -> AuthService.login -> UserRepository; the service validates the password '
         'and creates the session record, and the controller invokes Flask-Login.')
    band(page, 405, 'Quiz and attempt',
         'quiz_new -> builder -> QuizService.save_quiz. attempt start delegates to '
         'AttemptService.start_quiz; submission delegates to AttemptService.submit and grading.')
    band(page, 500, 'Data and ownership',
         'A user and a quiz may each be linked to multiple attempts. Each attempt may have '
         'multiple answers. Attempt ownership and result visibility are enforced in services.')
    text(page, (63, 607, 530, 664),
         'Figure 17. Current-code MVC review. Full detailed relationships, all six sequence '
         'diagrams and wireframes remain to be reviewed by the team against the actual implementation.',
         9, MUTED, 'heit')

    page = original.new_page(width=595.2756, height=841.8898)
    header(page, 20)
    text(page, (63, 62, 530, 90), '6.2 Current-code Corrections', 17, INK, 'hebo')
    text(page, (63, 95, 530, 133),
         'The earlier figures are retained for visual continuity and are not a literal description of '
         'every current route or method. These corrections take precedence for team review.', 10.1)
    items = [
        ('Login - Fig. 4', 'POST /auth/login calls AuthService.login, not authenticate. Session creation occurs in the service.'),
        ('Course/content - Fig. 5', 'Course creation is POST /admin/courses/new using CourseService; chapters, topics and resources use ContentService.'),
        ('Quiz creation - Fig. 6', 'Quiz creation is POST /quizzes/new. quiz_new delegates to builder and QuizService.save_quiz.'),
        ('Start - Fig. 7', 'POST /attempt/start/<quiz_id> calls AttemptService.start_quiz, then redirects to the attempt page.'),
        ('Submit/timeout - Fig. 8', 'AttemptService.submit handles a normal submission; GradingService finalizes. Expiration is also checked on requests.'),
        ('Announcements - Fig. 9', 'List is GET /announcements/; creation uses POST /announcements/new. The service selects published or all notices by role.'),
        ('Wireframes / database', 'The login screen links to self-registration; the attempt screen supports Hold. quiz_attempts.paused_at exists in schema and model but is omitted from the historical ERD and dictionary.'),
    ]
    y=140
    for title, desc in items:
        text(page, (63,y,530,y+15), title, 10, BLUE, 'hebo')
        text(page, (63,y+17,530,y+51), desc, 9.1)
        y += 66
    text(page, (63, 610, 530, 669),
         'Review scope: a complete end-to-end validation of every UML element, association, '
         'sequence and wireframe is still required. Original SRS and design PDFs were not modified.', 9.3)
    text(page, (63, 689, 530, 747),
         'Team ID: the representative stated that no team number is available. Team members and '
         'instructor should verify the submission cover, permitted assistance, and official naming rules.', 9.3)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    original.save(OUTPUT, garbage=4, deflate=True)
    original.close()
    print(OUTPUT)

if __name__ == '__main__':
    main()
