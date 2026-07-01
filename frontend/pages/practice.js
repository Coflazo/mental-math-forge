import { api, formatPercent, formatTime, navigate, state } from "../app.js";
import { answerInput } from "../components/answerInput.js";

const MODE_HINTS = {
  left_to_right_add_tens_then_ones: "Split the second number into tens and ones. Add the tens first.",
  left_to_right_add_hundreds_tens_ones: "Split the second number by place value. Add from the largest place down.",
  add_round_number_then_subtract_extra: "Round the second number up, add that easier number, then subtract the extra.",
  left_to_right_larger_addition: "Add the largest useful chunk first, then finish with the rest.",
  left_to_right_subtract_tens_then_ones: "Split the second number into tens and ones. Subtract tens first.",
  subtract_round_number_then_add_back: "Round the second number up, subtract it, then add back what you over-subtracted.",
  left_to_right_subtract_hundreds_tens_ones: "Subtract hundreds first, then tens, then ones.",
  complement_to_100: "Find the distance from the number to 100.",
  round_to_next_hundred_and_add_complement: "Round the second number up to the next hundred, then add back its complement.",
  four_digit_minus_three_digit_complement: "Subtract the next hundred first, then add back the complement.",
};

export async function renderPractice(view, chapterId, moduleId) {
  const modules = await api(`/api/chapters/${chapterId}/modules`);
  const module = modules.modules.find((item) => item.module_id === moduleId);
  if (!module) throw new Error("Module not found.");

  const session = await api("/api/session/start", {
    method: "POST",
    body: JSON.stringify({ chapter_id: chapterId, module_id: moduleId }),
  });
  state.activePractice = {
    sessionId: session.session_id,
    chapterId,
    moduleId,
    currentQuestion: null,
    questionStartedAt: 0,
    ended: false,
  };

  view.innerHTML = `
    <section class="practice-shell">
      <div class="practice-top">
        <div>
          <p class="breadcrumb">${chapterId.replace("_", " ")} / ${module.title}</p>
          <h1>${module.title}</h1>
        </div>
        <button id="end-session" class="button secondary">End Session</button>
      </div>

      <div class="mode-switch" role="group" aria-label="Practice mode">
        <button class="active" data-mode="practice">Practice only</button>
        <button data-mode="method">Show method after answer</button>
        <button data-mode="learn">Learn mode</button>
      </div>

      <article class="problem-card">
        <div id="method-hint" class="method-hint hidden"></div>
        <div id="problem" class="problem">Loading...</div>
        ${answerInput()}
        <div class="practice-actions">
          <button id="check-answer" class="button primary">Check</button>
          <button id="next-question" class="button secondary hidden">Next</button>
        </div>
        <div id="feedback" class="feedback hidden"></div>
      </article>

      <section class="live-stats">
        <div><span>Questions</span><strong id="stat-questions">0</strong></div>
        <div><span>Accuracy</span><strong id="stat-accuracy">0%</strong></div>
        <div><span>Streak</span><strong id="stat-streak">0</strong></div>
        <div><span>Average time</span><strong id="stat-time">0.0s</strong></div>
      </section>
    </section>
  `;

  let mode = "practice";
  const input = view.querySelector("#answer-input");
  const problem = view.querySelector("#problem");
  const feedback = view.querySelector("#feedback");
  const hint = view.querySelector("#method-hint");
  const checkButton = view.querySelector("#check-answer");
  const nextButton = view.querySelector("#next-question");

  async function loadQuestion() {
    feedback.className = "feedback hidden";
    feedback.innerHTML = "";
    nextButton.classList.add("hidden");
    checkButton.disabled = false;
    input.disabled = false;
    input.value = "";
    const question = await api("/api/question/new", {
      method: "POST",
      body: JSON.stringify({
        session_id: session.session_id,
        chapter_id: chapterId,
        module_id: moduleId,
      }),
    });
    state.activePractice.currentQuestion = question;
    state.activePractice.questionStartedAt = performance.now();
    problem.textContent = question.prompt;
    renderHint();
    input.focus();
  }

  function renderHint() {
    const question = state.activePractice.currentQuestion;
    if (mode === "learn" && question?.method_id) {
      hint.textContent = MODE_HINTS[question.method_id] || "Use the module method, then enter the final answer.";
      hint.classList.remove("hidden");
    } else {
      hint.classList.add("hidden");
    }
  }

  function renderStats(stats) {
    view.querySelector("#stat-questions").textContent = stats.questions;
    view.querySelector("#stat-accuracy").textContent = formatPercent(stats.accuracy);
    view.querySelector("#stat-streak").textContent = stats.current_streak;
    view.querySelector("#stat-time").textContent = formatTime(stats.average_time_ms);
  }

  function renderFeedback(result) {
    const status = result.correct ? "Correct." : "Not quite.";
    const showMethod = mode !== "practice";
    const steps = result.steps || [];
    feedback.className = `feedback ${result.correct ? "correct" : "wrong"}`;
    feedback.innerHTML = `
      <strong>${status}</strong>
      ${showMethod ? `
        <p>Your answer: ${result.user_answer}</p>
        <p>Correct answer: ${result.correct_answer}</p>
        ${steps.length ? `<ol>${steps.map((step) => `<li>${step}</li>`).join("")}</ol>` : ""}
      ` : ""}
    `;
    if (result.correct) {
      setTimeout(loadQuestion, 600);
    } else {
      nextButton.classList.remove("hidden");
    }
  }

  async function submitAnswer() {
    const question = state.activePractice.currentQuestion;
    if (!question || checkButton.disabled) return;
    const userAnswer = input.value.trim();
    if (!userAnswer) {
      feedback.className = "feedback wrong";
      feedback.textContent = "Please enter a number.";
      return;
    }

    checkButton.disabled = true;
    input.disabled = true;
    const timeMs = Math.round(performance.now() - state.activePractice.questionStartedAt);
    try {
      const result = await api("/api/answer/check", {
        method: "POST",
        body: JSON.stringify({
          session_id: session.session_id,
          question_id: question.question_id,
          user_answer: userAnswer,
          time_ms: timeMs,
        }),
      });
      renderStats(result.session_stats);
      renderFeedback(result);
    } catch (error) {
      feedback.className = "feedback wrong";
      feedback.textContent = error.message;
      checkButton.disabled = false;
      input.disabled = false;
      input.focus();
    }
  }

  view.querySelector(".mode-switch").addEventListener("click", (event) => {
    const button = event.target.closest("[data-mode]");
    if (!button) return;
    mode = button.dataset.mode;
    view.querySelectorAll(".mode-switch button").forEach((item) => item.classList.toggle("active", item === button));
    renderHint();
  });

  input.addEventListener("input", () => {
    input.value = input.value.replace(/[^\d]/g, "");
  });
  input.addEventListener("keydown", (event) => {
    if (event.key === "Enter") submitAnswer();
    if (event.key === "Escape") navigate("#/dashboard");
  });
  checkButton.addEventListener("click", submitAnswer);
  nextButton.addEventListener("click", loadQuestion);
  view.querySelector("#end-session").addEventListener("click", () => navigate("#/dashboard"));

  await loadQuestion();
}
