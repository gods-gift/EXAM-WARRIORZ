let currentQuestionIndex = 0;
let questions = []; // Array to store questions and answers

// Fetch questions and answers from the server
function loadReviewData() {
  fetch("/api/getQuestions") // Replace with your backend API route
    .then(response => response.json())
    .then(data => {
      questions = data.questions || [];
      if (questions.length > 0) {
        displayQuestion(currentQuestionIndex);
      } else {
        alert("No questions available to review.");
      }
    })
    .catch(error => console.error("Error fetching review data:", error));
}

// Display a question along with options, user's answer, and the correct answer
function displayQuestion(index) {
  const question = questions[index];
  if (!question) return;

  document.getElementById("question-index").textContent = `Question ${index + 1}`;
  document.getElementById("question-text").innerHTML = question.question;

  // Render options
  const optionsList = document.getElementById("options-list");
  optionsList.innerHTML = ""; // Clear existing options
  for (let i = 1; i <= 4; i++) {
    const optionElement = document.createElement("li");
    const optionText = question[`option ${i}`];
    optionElement.className = "list-group-item";

    if (question.selectedAnswer == i) {
      optionElement.classList.add("list-group-item-warning");
    }
    if (question.correct_option == i) {
      optionElement.classList.add("list-group-item-success");
    }

    optionElement.textContent = optionText;
    optionsList.appendChild(optionElement);
  }

  // Display selected and correct answers
  document.getElementById("selected-answer").textContent = question.selectedAnswer
    ? `Option ${question.selectedAnswer}`
    : "Not Attempted";
  document.getElementById("correct-answer").textContent = `Option ${question.correct_option}`;

  // Re-render MathJax for equations
  if (window.MathJax) MathJax.typeset();
}

// Event listeners for navigation
document.getElementById("previous-btn").addEventListener("click", () => {
  if (currentQuestionIndex > 0) {
    currentQuestionIndex--;
    displayQuestion(currentQuestionIndex);
  }
});

document.getElementById("next-btn").addEventListener("click", () => {
  if (currentQuestionIndex < questions.length - 1) {
    currentQuestionIndex++;
    displayQuestion(currentQuestionIndex);
  }
});

// Initialize review page
document.addEventListener("DOMContentLoaded", loadReviewData);
