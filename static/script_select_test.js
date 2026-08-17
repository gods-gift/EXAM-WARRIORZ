let currentPage = 1;
let selectedExam = '';
let selectedSubjects = [];
let selectedQuestions = 0;
let selectedTime = 30;
let selectedChapters = {};

// ── Chapters data — must match MongoDB collection names exactly ───────────────
const chaptersData = {
  Physics: [
    "Laws_of_Motion", "Work_Energy_and_Power", "Gravitation",
    "Electrostatics", "Current_Electricity", "Heat_and_Thermodynamics",
    "Simple_Harmonic_Motion", "Rotational_Motion", "Waves",
    "Electromagnetic_Induction", "Wave_Optics", "Atoms_and_Nuclei"
  ],
  Chemistry: [
    "Some_Basic_Concepts_of_Chemistry", "Structure_of_Atom",
    "Chemical_Equilibrium", "Electrochemistry", "Chemical_Kinetics",
    "Solutions", "Thermodynamics", "Chemical_Bonding_and_Molecular_Structure"
  ],
  Biology: [
    "Plant_Kingdom", "Biological_Classification",
    "Photosynthesis_in_Higher_Plants", "Morphology_of_Flowering_Plants",
    "Digestion_and_Absorption", "Breathing_and_Exchange_of_Gases",
    "Human_Reproduction", "Principles_of_Inheritance_and_Variation"
  ],
  Mathematics: [
    "Limits_Continuity_and_Differentiability", "Matrices_and_Determinants",
    "Probability", "Integral_Calculus", "Differential_Equations",
    "Complex_Numbers", "Sequences_and_Series", "Vector_Algebra",
    "Permutations_and_Combinations", "Binomial_Theorem", "Trigonometry",
    "Coordinate_Geometry"
  ]
};

// ── Page navigation ───────────────────────────────────────────────────────────
function nextPage() {
  // Validate before moving forward
  if (currentPage === 1 && !selectedExam) {
    alert('Please select an exam first.'); return;
  }
  if (currentPage === 2 && selectedSubjects.length === 0) {
    alert('Please select at least one subject.'); return;
  }
  if (currentPage === 3 && selectedQuestions === 0) {
    alert('Please select the number of questions.'); return;
  }

  if (currentPage < 4) {
    showPage(currentPage + 1);
    if (currentPage === 4) loadChapters();
  }
}

function prevPage() {
  if (currentPage > 1) showPage(currentPage - 1);
}

function showPage(n) {
  // Hide current
  document.getElementById(`page${currentPage}`).classList.remove('active');
  document.getElementById(`step${currentPage}`).classList.remove('active');
  document.getElementById(`step${currentPage}`).classList.add('done');
  // Show new
  currentPage = n;
  document.getElementById(`page${currentPage}`).classList.add('active');
  document.getElementById(`step${currentPage}`).classList.add('active');
  document.getElementById(`step${currentPage}`).classList.remove('done');
  // Load chapters when reaching page 4
  if (currentPage === 4) {
    loadChapters();
    updatePreview();
  }
}

// ── Exam selection ────────────────────────────────────────────────────────────
function selectExam(exam) {
  selectedExam = exam;
  selectedSubjects = [];

  // Update chip styles
  document.querySelectorAll('#page1 .option-chip').forEach(el => el.classList.remove('selected'));
  event.currentTarget.classList.add('selected');

  // Show/hide Biology vs Mathematics based on exam
  const bioChip  = document.querySelector('.option-chip.bot');
  const mathChip = document.querySelector('.option-chip.maths');

  // map exam name to what's stored — "JEE Main" button passes "JEE"
  if (exam === 'JEE') {
    if (bioChip)  bioChip.closest ? bioChip.classList.add('hidden') : null;
    if (mathChip) mathChip.classList.remove('hidden');
    document.querySelector('.option-chip.bot').style.display = 'none';
    document.querySelector('.option-chip.maths').style.display = '';
  } else {
    document.querySelector('.option-chip.bot').style.display = '';
    document.querySelector('.option-chip.maths').style.display = 'none';
  }

  // Clear any selected subjects
  document.querySelectorAll('#page2 .option-chip').forEach(el => el.classList.remove('selected'));
}

// ── Subject toggle ────────────────────────────────────────────────────────────
function toggleSubject(subject) {
  const idx = selectedSubjects.indexOf(subject);
  if (idx > -1) {
    selectedSubjects.splice(idx, 1);
    event.currentTarget.classList.remove('selected');
  } else {
    selectedSubjects.push(subject);
    event.currentTarget.classList.add('selected');
  }
}

// ── Question count ────────────────────────────────────────────────────────────
function selectQuestions(n) {
  selectedQuestions = n;
  document.querySelectorAll('#page3 .options-grid .option-chip').forEach(el => el.classList.remove('selected'));
  event.currentTarget.classList.add('selected');
}

// ── Time slider ───────────────────────────────────────────────────────────────
function updateTimeLabel(value) {
  selectedTime = parseInt(value);
  document.getElementById('time-display').textContent = `${value} min`;
}

// ── Load chapters ─────────────────────────────────────────────────────────────
function loadChapters() {
  const container = document.getElementById('chapters-container');
  container.innerHTML = '';
  selectedChapters = {};

  selectedSubjects.forEach(subject => {
    const chapters = chaptersData[subject] || [];
    selectedChapters[subject] = [];

    const block = document.createElement('div');
    block.className = 'subject-block';
    block.innerHTML = `
      <div class="subject-block-title">
        ${subject}
        <span style="margin-left:12px;font-size:0.72rem;cursor:pointer;color:var(--muted);font-weight:400;"
              onclick="selectAllChapters('${subject}', this)">Select all</span>
      </div>
      <div class="chapters-grid" id="chapters-${subject}"></div>
    `;
    container.appendChild(block);

    const grid = document.getElementById(`chapters-${subject}`);
    chapters.forEach(chapter => {
      const chip = document.createElement('div');
      chip.className = 'chapter-chip';
      chip.textContent = chapter.replace(/_/g, ' ');
      chip.onclick = () => toggleChapter(subject, chapter, chip);
      grid.appendChild(chip);
    });
  });
}

function toggleChapter(subject, chapter, el) {
  const idx = selectedChapters[subject].indexOf(chapter);
  if (idx > -1) {
    selectedChapters[subject].splice(idx, 1);
    el.classList.remove('selected');
  } else {
    selectedChapters[subject].push(chapter);
    el.classList.add('selected');
  }
}

function selectAllChapters(subject, btn) {
  const chapters = chaptersData[subject] || [];
  const allSelected = selectedChapters[subject].length === chapters.length;

  if (allSelected) {
    selectedChapters[subject] = [];
    document.querySelectorAll(`#chapters-${subject} .chapter-chip`).forEach(c => c.classList.remove('selected'));
    btn.textContent = 'Select all';
  } else {
    selectedChapters[subject] = [...chapters];
    document.querySelectorAll(`#chapters-${subject} .chapter-chip`).forEach(c => c.classList.add('selected'));
    btn.textContent = 'Deselect all';
  }
}

// ── Preview ───────────────────────────────────────────────────────────────────
function updatePreview() {
  document.getElementById('preview-exam').textContent = selectedExam || '—';
  document.getElementById('preview-subjects').textContent = selectedSubjects.join(', ') || '—';
  document.getElementById('preview-questions').textContent =
    selectedQuestions && selectedSubjects.length
      ? `${selectedQuestions} × ${selectedSubjects.length} = ${selectedQuestions * selectedSubjects.length} total`
      : '—';
  document.getElementById('preview-time').textContent =
    document.getElementById('time') ? `${document.getElementById('time').value} minutes` : '—';
}

// ── Submit ────────────────────────────────────────────────────────────────────
function finishSetup() {
  // Validate chapters
  for (const subject of selectedSubjects) {
    if (!selectedChapters[subject] || selectedChapters[subject].length === 0) {
      alert(`Please select at least one chapter for ${subject}.`);
      return;
    }
  }

  updatePreview();

  const payload = {
    exam_type: selectedExam,
    selected_subjects: selectedSubjects,
    questions_per_subject: selectedQuestions,
    time_limit: parseInt(document.getElementById('time').value),
    selected_chapters: selectedChapters
  };

  fetch('/select_test', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  })
  .then(r => r.json())
  .then(data => {
    if (data.status === 'success') {
      window.location.href = `/start_test?test_id=${data.test_id}`;
    } else {
      alert('Error: ' + (data.error || 'Could not start test'));
    }
  })
  .catch(err => console.error('Error:', err));
}

// ── Init ──────────────────────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  // Hide maths chip by default (shown for JEE only)
  const mathChip = document.querySelector('.option-chip.maths');
  if (mathChip) mathChip.style.display = 'none';
});
