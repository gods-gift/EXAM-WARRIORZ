// In-memory answer backup (replaces localStorage which is unreliable)
const answerBackup = {};

let totalQuestions;
let totalMarks;
let score = 0;
let finalMarks;
let currentQuestionIndex = 0;
let questions = []; 
let review = false;
let subjectDetails = {};
let subjectButtonIds = {};
let num_of_subjects;
let questions_per_subject;

let notVisited = 0;
let visitedFlags = [];
let notAnswered = 0;
let answered = 0;
let markedForReview = 0;

let correct_ans = 0;
let incorrect_ans = 0;
let attempted = 0;
let unattempted = 0;

function loadTestData() {
  fetch("/api/getQuestions")
    .then((response) => response.json())
    .then((data) => {
      if (data.error) {
        console.error("API error:", data.error);
        document.getElementById("question-text").innerText = "Error loading questions: " + data.error;
        return;
      }
      questions = data.questions || [];
      if (questions.length === 0) {
        document.getElementById("question-text").innerText = "No questions found for this test.";
        return;
      }
      notVisited = questions.length;
      notAnswered = questions.length;
      document.getElementById("not-answered").innerText = `${notAnswered}`;
      document.getElementById("not-visited").innerText = `${notVisited}`;
      displayQuestion(currentQuestionIndex);
      initializeQuestionPalette();
      const firstSub = document.querySelector(".subject-btn");
      if (firstSub) {
        firstSub.click();
      } else {
        console.error('Element with class "subject-btn" not found.');
      }
    })
    .catch((error) => {
      console.error("Error fetching questions:", error);
      document.getElementById("question-text").innerText = "Failed to load questions. Please refresh.";
    });
}

function displayQuestion(index) {
  clickSubjectButton(index);

  if (!review && visitedFlags[index] === undefined) {
    notVisited--;
    document.getElementById("not-visited").innerText = `${notVisited}`;
  }
  visitedFlags[index] = true;
  const question = questions[index];

  if (!question) {
    console.error("No question at index", index);
    return;
  }

  document.getElementById("question-number").textContent = `Question ${index + 1}:`;
  document.getElementById("question-text").innerHTML = question.question || "Question text unavailable";

  const optionsList = document.getElementById("options-list");
  optionsList.innerHTML = ""; 

  for (let i = 1; i <= 4; i++) {
    const optionElement = document.createElement("li");
    const optionText = question[`option ${i}`] || `Option ${i} unavailable`;

    const radioButtonHTML = `
        <input type="radio" id="option${i}" name="option" value="${i}" ${review ? "disabled" : ""}>
        <label for="option${i}"> ${optionText} </label> <br>`;
    optionElement.innerHTML = radioButtonHTML;

    if (question.selectedAnswer && question.selectedAnswer == i) {
      optionElement.querySelector('input[type="radio"]').checked = true;
    }

    optionsList.appendChild(optionElement);
  }

  if (!review) {
    document.getElementById("save-next-btn").disabled = true;
    document.getElementById("dash").style.display = "none";
    document.querySelectorAll('input[name="option"]').forEach((option) => {
      option.addEventListener("change", () => {
        document.getElementById("save-next-btn").disabled = false;
        document.getElementById("review-btn").disabled = false;
      });
    });
    document.getElementById("review-btn").disabled = true;
  }

  if (review) {
    document.getElementById("selected-answer").textContent = `Selected Option: ${
      question.selectedAnswer != null ? question.selectedAnswer : "Not Attempted"
    }`;
    document.getElementById("correct-answer").textContent = `Correct Option: ${question.correct_option}`;
    if (question.selectedAnswer == question.correct_option) {
      document.getElementById("selected-answer").classList.add("correct-ans");
      document.getElementById("selected-answer").classList.remove("incorrect-ans");
    } else {
      document.getElementById("selected-answer").classList.add("incorrect-ans");
      document.getElementById("selected-answer").classList.remove("correct-ans");
    }
    document.getElementById("answer").innerHTML = question.answer || "";

    document.getElementById("review-btn").style.display = "none";
    document.getElementById("submit-btn").style.display = "none";
    document.getElementById("dash").style.display = "inline-block";
    document.getElementById("clear-btn").style.display = "none";
    document.getElementById("save-next-btn").style.display = "none";
    document.getElementById("next-btn").style.display = "inline-block";

    document.getElementById("timer").style.display = "none";
    document.getElementById("timer-divider").style.display = "none";
  }

  if (window.MathJax) MathJax.typeset();
}

function initializeQuestionPalette() {
  const palette = document.getElementById("question-palette");
  createQuestionButtons(palette);
  initializeSubjectButtons();
}

function createQuestionButtons(palette) {
  questions.forEach((_, index) => {
    const questionBtn = document.createElement("button");
    questionBtn.textContent = index + 1;
    questionBtn.classList.add("not-answered", "number-btn");
    questionBtn.dataset.questionIndex = index;
    questionBtn.addEventListener("click", () => handleQuestionButtonClick(index));
    palette.appendChild(questionBtn);
  });
}

function handleQuestionButtonClick(index) {
  currentQuestionIndex = index;
  displayQuestion(index);
}

function initializeSubjectButtons() {
  const subjectButtons = document.querySelectorAll(".subject-btn");
  subjectButtons.forEach((button) => {
    button.addEventListener("click", () => handleSubjectButtonClick(button, subjectButtons));
  });
}

function handleSubjectButtonClick(selectedButton, subjectButtons) {
  resetSubjectButtonStyles(subjectButtons);
  highlightSelectedButton(selectedButton);
  const numOfQuestions = parseNumOfQuestions(selectedButton.textContent);
  const [startRange, endRange] = calculateQuestionRange(selectedButton.classList[1], numOfQuestions);
  toggleQuestionButtonsDisplay(startRange, endRange);
}

function resetSubjectButtonStyles(subjectButtons) {
  subjectButtons.forEach((btn) => { btn.style.backgroundColor = "#006666"; });
}

function highlightSelectedButton(button) {
  button.style.backgroundColor = "#009999";
}

function parseNumOfQuestions(textContent) {
  const cleanedString = textContent.replace(/\D/g, "");
  return cleanedString ? parseInt(cleanedString, 10) : 0;
}

function calculateQuestionRange(classNumber, numOfQuestions) {
  const classIndex = parseInt(classNumber.split("-")[1], 10);
  const startRange = classIndex * numOfQuestions + 1;
  const endRange = startRange + (numOfQuestions - 1);
  return [startRange, endRange];
}

function toggleQuestionButtonsDisplay(startRange, endRange) {
  const numberButtons = document.querySelectorAll(".number-btn");
  numberButtons.forEach((button) => {
    const numValue = parseInt(button.textContent);
    button.style.display = numValue >= startRange && numValue <= endRange ? "inline-block" : "none";
  });
}

function clickSubjectButton(questionIndex) {
  const subjectButtons = document.querySelectorAll(".subject-btn");
  let totalQuestionsSeen = 0;
  for (const button of subjectButtons) {
    const numOfQuestions = parseNumOfQuestions(button.textContent);
    if (questionIndex < totalQuestionsSeen + numOfQuestions) {
      handleSubjectButtonClick(button, subjectButtons);
      break;
    }
    totalQuestionsSeen += numOfQuestions;
  }
}

function updateButtonColor(index, colorClass) {
  const button = document.querySelector(`button[data-question-index="${index}"]`);
  if (button) {
    button.classList.remove("not-answered", "answered");
    button.classList.add(colorClass);
  }
}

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
  } else {
    alert("End of questions");
  }
});

document.getElementById("save-next-btn").addEventListener("click", () => {
  saveAnswer(currentQuestionIndex);
  updateButtonColor(currentQuestionIndex, "answered");

  if (questions[currentQuestionIndex].markedForReview == true) {
    questions[currentQuestionIndex].markedForReview = false;
    markedForReview--;
    document.getElementById("marked-review").innerText = `${markedForReview}`;
  }

  currentQuestionIndex++;
  if (currentQuestionIndex < questions.length) {
    displayQuestion(currentQuestionIndex);
  } else {
    alert("End of questions");
  }
});

document.getElementById("clear-btn").addEventListener("click", () => {
  document.querySelectorAll('input[name="option"]').forEach((option) => (option.checked = false));
  delete answerBackup[`question_${currentQuestionIndex}`];
  if (questions[currentQuestionIndex].selectedAnswer != null) {
    answered--;
    notAnswered++;
    document.getElementById("answered").innerText = `${answered}`;
    document.getElementById("not-answered").innerText = `${notAnswered}`;
  }
  if (questions[currentQuestionIndex].markedForReview == true) {
    questions[currentQuestionIndex].markedForReview = false;
    markedForReview--;
    document.getElementById("marked-review").innerText = `${markedForReview}`;
  }
  questions[currentQuestionIndex].selectedAnswer = null;
  updateButtonColor(currentQuestionIndex, "not-answered");
});

document.getElementById("review-btn").addEventListener("click", () => {
  saveAnswer(currentQuestionIndex);
  markForReview(currentQuestionIndex);
  updateButtonColor(currentQuestionIndex, "marked-review");
  currentQuestionIndex++;
  if (currentQuestionIndex < questions.length) {
    displayQuestion(currentQuestionIndex);
  } else {
    alert("End of questions");
  }
});

function saveAnswer(index) {
  if (questions[index].selectedAnswer == null) {
    answered++;
    notAnswered--;
    document.getElementById("answered").innerText = `${answered}`;
    document.getElementById("not-answered").innerText = `${notAnswered}`;
  }
  const selectedOption = document.querySelector('input[name="option"]:checked');
  if (selectedOption) {
    questions[index].selectedAnswer = selectedOption.value;
    answerBackup[`question_${index}`] = {
      selectedAnswer: selectedOption.value,
      correctAnswer: questions[index].correct_option,
    };
  }
}

function markForReview(index) {
  questions[index].markedForReview = true;
  markedForReview++;
  document.getElementById("marked-review").innerText = `${markedForReview}`;
}

function submitTest() {
  const modifiedQuestions = questions.map((q) => ({
    _id: q._id,
    selectedAnswer: q.selectedAnswer,
  }));
  fetch("/api/updateAnswers", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      questions: modifiedQuestions,
      total_score: score,
      max_marks: totalMarks,
      percentage_score: finalMarks,
      correct: correct_ans,
      incorrect: incorrect_ans,
      attempted: attempted,
      unattempted: unattempted,
      subjectDetails: subjectDetails
    }),
  })
    .then((response) => response.json())
    .then((data) => {
      if (data.success) {
        console.log("Answers saved successfully.");
      } else {
        console.error("Error updating answers:", data.error);
      }
    })
    .catch((error) => console.error("Network error:", error));
}

const para = document.getElementById("total-time");
const cleanedString = para.textContent.replace(/\D/g, "");
let total_time_in_mins = cleanedString ? parseInt(cleanedString, 10) : 0;
let duration = total_time_in_mins * 60;
const timerDisplay = document.getElementById("timer-display");

let timer;
let startDuration;

function startTimer() {
  startDuration = duration;
  timer = setInterval(() => {
    const minutes = Math.floor(duration / 60);
    const seconds = duration % 60;
    timerDisplay.textContent = `${minutes}:${seconds < 10 ? "0" : ""}${seconds}`;
    if (duration <= 0) {
      clearInterval(timer);
      alert("Time's up!");
      gradeTest();
      submitTest();
    }
    duration--;
  }, 1000);
}

document.getElementById("submit-btn").addEventListener("click", () => {
  clearInterval(timer);
  gradeTest();
  submitTest();
});

window.onload = function () {
  startTimer();
  loadTestData();
};

function gradeTest() {
  extract_subjects();
  const elapsedTime = startDuration - duration;
  const hours = Math.floor(elapsedTime / 3600);
  const minutes = Math.floor((elapsedTime % 3600) / 60);
  const seconds = elapsedTime % 60;

  totalQuestions = questions.length;
  totalMarks = totalQuestions * 4;

  subjectButtonIds.forEach(subject => {
    subjectDetails[subject] = { marks: 0, correct: 0, incorrect: 0, percentage: 0, attempted: 0, unattempted: 0 };
  });

  num_of_subjects = subjectButtonIds.length;
  questions_per_subject = Math.floor(totalQuestions / num_of_subjects);
  const extraQuestions = totalQuestions % num_of_subjects;
  let questionRanges = [];
  let startIndex = 0;

  subjectButtonIds.forEach((subject, index) => {
    const additionalQuestion = index < extraQuestions ? 1 : 0;
    const endIndex = startIndex + questions_per_subject + additionalQuestion - 1;
    questionRanges.push({ subject, start: startIndex, end: endIndex });
    startIndex = endIndex + 1;
  });

  for (let i = 0; i < totalQuestions; i++) {
    const backupData = answerBackup[`question_${i}`];
    if (backupData) {
      const selectedAnswer = backupData.selectedAnswer;
      const correctAnswer = backupData.correctAnswer;
      const currentSubject = questionRanges.find(range => i >= range.start && i <= range.end);
      if (currentSubject) {
        const subjectName = currentSubject.subject;
        if (selectedAnswer === correctAnswer) {
          score += 4;
          correct_ans++;
          subjectDetails[subjectName].marks += 4;
          subjectDetails[subjectName].correct++;
        } else if (selectedAnswer != null) {
          score--;
          incorrect_ans++;
          subjectDetails[subjectName].marks -= 1;
          subjectDetails[subjectName].incorrect++;
        }
      }
    }
  }

  subjectButtonIds.forEach(subject => {
    subjectDetails[subject].percentage = ((subjectDetails[subject].marks / (4 * questions_per_subject)) * 100).toFixed(2);
    subjectDetails[subject].attempted = subjectDetails[subject].correct + subjectDetails[subject].incorrect;
    subjectDetails[subject].unattempted = questions_per_subject - subjectDetails[subject].attempted;
  });

  attempted = correct_ans + incorrect_ans;
  unattempted = totalQuestions - attempted;
  finalMarks = ((score / totalMarks) * 100).toFixed(2);

  document.getElementById("test-container").style.display = "none";
  document.getElementById("test-result").style.display = "block";
  document.getElementById("score").innerText = `${score}/${totalMarks}`;
  document.getElementById("percentage").innerText = `${finalMarks}%`;
  document.getElementById("time-elapsed").innerText = `${hours}h ${minutes}m ${seconds}s`;
  document.getElementById("correct").innerText = `${correct_ans}`;
  document.getElementById("incorrect").innerText = `${incorrect_ans}`;
  document.getElementById("attempted").innerText = `${attempted}`;
  document.getElementById("unattempted").innerText = `${unattempted}`;
}

document.getElementById("review-test").addEventListener("click", () => {
  document.getElementById("test-container").style.display = "flex";
  document.getElementById("test-result").style.display = "none";
  review = true;
  currentQuestionIndex = 0;
  displayQuestion(currentQuestionIndex);
});

function extract_subjects() {
  const subjectButtons = document.querySelectorAll(".subject-btn");
  subjectButtonIds = Array.from(subjectButtons)
    .filter((button) => button.id)
    .map((button) => button.id);
  subjectButtonIds.forEach((subject) => {
    subjectDetails[subject] = { marks: 0, correct: 0, incorrect: 0, percentage: 0, attempted: 0, unattempted: 0 };
  });
}

window.addEventListener("beforeunload", function (event) {
  event.preventDefault();
});