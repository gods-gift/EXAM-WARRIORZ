let currentQuestionIndex = 0;
let questions = [];

function loadReviewData() {
  fetch('/api/getQuestions')
    .then(r => r.json())
    .then(data => {
      questions = data.questions || [];
      if (questions.length === 0) {
        document.getElementById('question-text').textContent = 'No questions available.';
        return;
      }
      document.getElementById('total-q').textContent = questions.length;
      buildPalette();
      displayQuestion(0);
    })
    .catch(err => console.error('Error:', err));
}

function displayQuestion(index) {
  currentQuestionIndex = index;
  const q = questions[index];
  if (!q) return;

  // Update counters
  document.getElementById('q-counter').textContent = `Question ${index + 1} of ${questions.length}`;
  document.getElementById('question-number').textContent = `Q${index + 1}`;
  document.getElementById('current-q').textContent = index + 1;
  document.getElementById('nav-progress').textContent = `Q${index + 1}`;
  document.getElementById('question-text').innerHTML = q.question || '';

  // Options
  const list = document.getElementById('options-list');
  list.innerHTML = '';
  for (let i = 1; i <= 4; i++) {
    const optText = q[`option ${i}`] || '';
    const li = document.createElement('li');
    li.className = 'option-item';

    const isCorrect = String(q.correct_option) === String(i);
    const isSelected = String(q.selectedAnswer) === String(i);

    if (isCorrect && isSelected) {
      li.classList.add('correct-option');
    } else if (isCorrect) {
      li.classList.add('correct-option');
    } else if (isSelected) {
      li.classList.add('wrong-answer');
    }

    li.innerHTML = `<div class="option-dot"></div><div>${optText}</div>`;
    list.appendChild(li);
  }

  // Verdict
  const verdictEl = document.getElementById('verdict');
  verdictEl.style.display = 'block';
  if (!q.selectedAnswer) {
    verdictEl.className = 'verdict skipped';
    verdictEl.textContent = '⚠ Not attempted — Correct answer: Option ' + q.correct_option;
  } else if (String(q.selectedAnswer) === String(q.correct_option)) {
    verdictEl.className = 'verdict correct';
    verdictEl.textContent = '✓ Correct! +4 marks';
  } else {
    verdictEl.className = 'verdict incorrect';
    verdictEl.textContent = `✗ Incorrect — You chose Option ${q.selectedAnswer}, Correct: Option ${q.correct_option} (−1 mark)`;
  }

  // Explanation
  const expWrap = document.getElementById('explanation-wrap');
  const ansEl = document.getElementById('answer');
  if (q.answer) {
    expWrap.style.display = 'block';
    ansEl.innerHTML = q.answer;
  } else {
    expWrap.style.display = 'none';
  }

  // Palette highlight
  document.querySelectorAll('.p-btn').forEach((b, i) => {
    b.classList.toggle('active', i === index);
  });

  if (window.MathJax) MathJax.typeset();

  // Scroll to top
  document.querySelector('.question-scroll').scrollTop = 0;
}

function buildPalette() {
  const grid = document.getElementById('palette-grid');
  grid.innerHTML = '';
  questions.forEach((q, i) => {
    const btn = document.createElement('button');
    btn.className = 'p-btn';
    btn.textContent = i + 1;

    if (!q.selectedAnswer) {
      btn.classList.add('p-skipped');
    } else if (String(q.selectedAnswer) === String(q.correct_option)) {
      btn.classList.add('p-correct');
    } else {
      btn.classList.add('p-wrong');
    }

    btn.addEventListener('click', () => displayQuestion(i));
    grid.appendChild(btn);
  });
}

document.getElementById('previous-btn').addEventListener('click', () => {
  if (currentQuestionIndex > 0) displayQuestion(currentQuestionIndex - 1);
});

document.getElementById('next-btn').addEventListener('click', () => {
  if (currentQuestionIndex < questions.length - 1) displayQuestion(currentQuestionIndex + 1);
  else alert('You have reached the last question.');
});

document.addEventListener('DOMContentLoaded', loadReviewData);
