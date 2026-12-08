CREATE TABLE users (
	user_id INTEGER NOT NULL,
	name VARCHAR(100) NOT NULL,
	email VARCHAR(120) NOT NULL,
	password_hash VARCHAR(255) NOT NULL,
	role VARCHAR(10) NOT NULL,
	is_active BOOLEAN,
	PRIMARY KEY (user_id),
	CONSTRAINT ck_users_role CHECK (role IN ('ADMIN','STUDENT')),
	UNIQUE (email)
);

CREATE TABLE courses (
	course_id INTEGER NOT NULL,
	title VARCHAR(150) NOT NULL,
	description TEXT,
	status VARCHAR(10),
	PRIMARY KEY (course_id),
	CONSTRAINT ck_courses_status CHECK (status IN ('ACTIVE','INACTIVE'))
);

CREATE TABLE questions (
	question_id INTEGER NOT NULL,
	question_text TEXT NOT NULL,
	question_type VARCHAR(10) NOT NULL,
	points NUMERIC(5, 2),
	PRIMARY KEY (question_id),
	CONSTRAINT ck_questions_type CHECK (question_type IN ('MCQ','TRUE_FALSE'))
);

CREATE TABLE sessions (
	session_id VARCHAR(64) NOT NULL,
	user_id INTEGER NOT NULL,
	created_at DATETIME NOT NULL,
	expires_at DATETIME NOT NULL,
	PRIMARY KEY (session_id),
	FOREIGN KEY(user_id) REFERENCES users (user_id)
);

CREATE TABLE chapters (
	chapter_id INTEGER NOT NULL,
	course_id INTEGER NOT NULL,
	title VARCHAR(150) NOT NULL,
	display_order INTEGER NOT NULL,
	PRIMARY KEY (chapter_id),
	FOREIGN KEY(course_id) REFERENCES courses (course_id)
);

CREATE TABLE question_options (
	option_id INTEGER NOT NULL,
	question_id INTEGER NOT NULL,
	option_text VARCHAR(300) NOT NULL,
	is_correct BOOLEAN NOT NULL,
	PRIMARY KEY (option_id),
	FOREIGN KEY(question_id) REFERENCES questions (question_id)
);

CREATE TABLE quizzes (
	quiz_id INTEGER NOT NULL,
	course_id INTEGER NOT NULL,
	title VARCHAR(150) NOT NULL,
	time_limit_min INTEGER NOT NULL,
	attempt_limit INTEGER NOT NULL,
	result_visibility VARCHAR(20),
	auto_submit BOOLEAN,
	status VARCHAR(10),
	PRIMARY KEY (quiz_id),
	CONSTRAINT ck_quizzes_time CHECK (time_limit_min > 0),
	CONSTRAINT ck_quizzes_attempts CHECK (attempt_limit >= 1),
	CONSTRAINT ck_quizzes_visibility CHECK (result_visibility IN ('AFTER_SUBMISSION','ADMIN_RELEASE')),
	CONSTRAINT ck_quizzes_status CHECK (status IN ('DRAFT','PUBLISHED')),
	FOREIGN KEY(course_id) REFERENCES courses (course_id)
);

CREATE TABLE announcements (
	announcement_id INTEGER NOT NULL,
	admin_id INTEGER NOT NULL,
	title VARCHAR(150) NOT NULL,
	message TEXT NOT NULL,
	status VARCHAR(10),
	published_at DATETIME,
	PRIMARY KEY (announcement_id),
	CONSTRAINT ck_announcements_status CHECK (status IN ('DRAFT','PUBLISHED')),
	FOREIGN KEY(admin_id) REFERENCES users (user_id)
);

CREATE TABLE topics (
	topic_id INTEGER NOT NULL,
	chapter_id INTEGER NOT NULL,
	title VARCHAR(150) NOT NULL,
	content TEXT,
	display_order INTEGER NOT NULL,
	PRIMARY KEY (topic_id),
	FOREIGN KEY(chapter_id) REFERENCES chapters (chapter_id)
);

CREATE TABLE quiz_questions (
	quiz_id INTEGER NOT NULL,
	question_id INTEGER NOT NULL,
	display_order INTEGER NOT NULL,
	points NUMERIC(5, 2) NOT NULL,
	PRIMARY KEY (quiz_id, question_id),
	FOREIGN KEY(quiz_id) REFERENCES quizzes (quiz_id),
	FOREIGN KEY(question_id) REFERENCES questions (question_id)
);

CREATE TABLE quiz_attempts (
	attempt_id INTEGER NOT NULL,
	student_id INTEGER NOT NULL,
	quiz_id INTEGER NOT NULL,
	status VARCHAR(15) NOT NULL,
	started_at DATETIME NOT NULL,
	deadline_at DATETIME NOT NULL,
	submitted_at DATETIME,
	score NUMERIC(6, 2),
	paused_at DATETIME,
	PRIMARY KEY (attempt_id),
	CONSTRAINT ck_attempts_status CHECK (status IN ('IN_PROGRESS','SUBMITTED','AUTO_SUBMITTED','EXPIRED')),
	FOREIGN KEY(student_id) REFERENCES users (user_id),
	FOREIGN KEY(quiz_id) REFERENCES quizzes (quiz_id)
);

CREATE TABLE resources (
	resource_id INTEGER NOT NULL,
	topic_id INTEGER NOT NULL,
	title VARCHAR(150) NOT NULL,
	resource_type VARCHAR(5) NOT NULL,
	location VARCHAR(500) NOT NULL,
	PRIMARY KEY (resource_id),
	CONSTRAINT ck_resources_type CHECK (resource_type IN ('PDF','URL')),
	FOREIGN KEY(topic_id) REFERENCES topics (topic_id)
);

CREATE TABLE student_answers (
	answer_id INTEGER NOT NULL,
	attempt_id INTEGER NOT NULL,
	question_id INTEGER NOT NULL,
	selected_option_id INTEGER,
	is_correct BOOLEAN,
	PRIMARY KEY (answer_id),
	CONSTRAINT uq_attempt_question UNIQUE (attempt_id, question_id),
	FOREIGN KEY(attempt_id) REFERENCES quiz_attempts (attempt_id),
	FOREIGN KEY(question_id) REFERENCES questions (question_id),
	FOREIGN KEY(selected_option_id) REFERENCES question_options (option_id)
);
