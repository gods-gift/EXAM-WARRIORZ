# ExamWarriorz
This project aims to build a web-based test generator for creating custom exams tailored to various competitive exams such as JEE, NEET, and GATE. Users can choose specific topics, difficulty levels, and the number of questions to generate unique, personalized tests. The platform will offer a user-friendly interface, supporting both students and educators in creating timed practice tests with detailed solutions. Features include question shuffling, randomization, and performance tracking. The goal is to provide a holistic user experience, helping students practice effectively for their exams. It will be a login-based web application which will allow users to track their progress over time with personalized dashboards showing scores, strengths, and areas for improvement.

## Setup Instructions
## Prerequisites

Before running the application, make sure you have the following installed:

- **Python** (version 3.8 or higher)
- **MongoDB** (running locally on port 27017)
- **Flask** and the required Python packages (listed in `requirements.txt`)

You can install the Python dependencies by running:

```bash
pip install -r requirements.txt
```


## Installation
### Clone the repository:
git clone https://github.com/ayush-0727/ExamWarriorz.git

### Install dependencies:
pip install -r requirements.txt

### Start the MongoDB server on your local machine:
mongod

### Set up the MongoDB databases:
- **`questionsDatabase`**: Stores questions grouped by exam, subject, and chapter.
- **`userDatabase`**: Manages user accounts, test data, and performance reviews.

### Run the Flask application:
python app.py
Access the app in your browser at http://127.0.0.1:5000.

## File Structure

- **`app.py`**: This is the main Flask application file that contains all the routes and logic for handling the web application's functionality.
- **`/templates/`**: This folder contains HTML templates used for rendering the pages of the application.
- **`/static/`**: This folder includes static assets such as CSS, JavaScript, and images used by the application.
- **`requirements.txt`**: This file lists all the Python dependencies required to run the application. You can install them with `pip install -r requirements.txt`.
- **`/utils/auth.py`**: This file contains utility functions for password hashing and verification to ensure secure authentication.



## Usage

Follow these steps to use the application:

1. **Register and Login**
   - Navigate to `/register` to create a new user account.
   - Use the credentials to log in at `/login`.

2. **Select a Test**
   - After logging in, navigate to `/select_test`.
   - Choose the following options:
     - Exam type (e.g., NEET, JEE).
     - Subjects and chapters.
     - Number of questions per subject.
     - Time duration for the test.

3. **Take the Test**
   - The test starts at `/start_test` after selection.
   - Questions are displayed dynamically, and answers can be submitted within the time limit.

4. **Review Performance**
   - Navigate to `/review_performance` to view past test results and performance details.


## API Endpoints
/api/getQuestions:  Fetches questions for the current test session.
/api/updateAnswers: Updates answers and stores test performance in the database.

## Technologies Used

This project uses the following technologies:

- **Flask**: A web framework used for building the server-side application.
- **MongoDB**: A NoSQL database used to store question and user data.
- **Flask-Session**: A Flask extension that manages user sessions for maintaining state across requests.
- **Bootstrap**: A frontend framework used for modern UI styling and responsive design.



## Future Enhancements

### 1. Email Verification for User Registration
- Implement email verification during the user registration process to ensure that users are legitimate and to improve security.

### 2. Support for Uploading Custom Question Sets
- Allow users (or admins) to upload custom sets of questions for different exams, subjects, and chapters. This will extend the flexibility of the platform by enabling custom content.

### 3. Advanced Analytics for Test Performance
- Add advanced analytics and performance metrics after users complete their tests. This will include breakdowns of scores, time taken per question, accuracy, and other insights to help users improve their performance.



