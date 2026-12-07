"use client";

import { useState } from "react";
import { api } from "@/shared/api/client";

type Question = { id: number; question: string; options: string[] };
type Quiz = { quiz_id: number; topic: string; difficulty: string; questions: Question[] };
type Result = {
  correct: boolean;
  correct_answer: string;
  explanation: string;
  source_page: number;
  score: number;
  next_difficulty: string;
};

const card = "rounded-2xl border border-indigo-500/30 bg-white/5 p-8 shadow-[0_0_60px_rgba(99,102,241,0.3)]";
const button = "rounded-lg bg-indigo-500/40 px-5 py-2 transition hover:scale-105 hover:bg-indigo-500/60 disabled:opacity-50";

export default function QuizPage() {
  const [topic, setTopic] = useState("");
  const [difficulty, setDifficulty] = useState("easy");
  const [quiz, setQuiz] = useState<Quiz | null>(null);
  const [index, setIndex] = useState(0); // which question we are on
  const [picked, setPicked] = useState(""); // the option the user clicked
  const [result, setResult] = useState<Result | null>(null); // feedback for that click
  const [right, setRight] = useState(0); // number of correct answers
  const [nextLevel, setNextLevel] = useState("easy");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  // Ask the backend for a new quiz
  async function start() {
    setLoading(true);
    setError("");
    try {
      const data = await api("/api/quiz/generate", {
        method: "POST",
        body: JSON.stringify({ topic, difficulty }),
      });
      setQuiz(data);
      setIndex(0);
      setPicked("");
      setResult(null);
      setRight(0);
    } catch (e) {
      setError((e as Error).message);
    }
    setLoading(false);
  }

  // Send the chosen option to the backend and show the feedback
  async function choose(option: string) {
    if (!quiz || result) return;
    setPicked(option);
    try {
      const data = await api("/api/quiz/answer", {
        method: "POST",
        body: JSON.stringify({
          quiz_id: quiz.quiz_id,
          question_id: quiz.questions[index].id,
          user_answer: option,
        }),
      });
      setResult(data);
      setNextLevel(data.next_difficulty);
      if (data.correct) setRight(right + 1);
    } catch (e) {
      setError((e as Error).message);
    }
  }

  // Go to the next question
  function next() {
    setResult(null);
    setPicked("");
    setIndex(index + 1);
  }

  // Screen 1: setup
  if (!quiz) {
    return (
      <div className={`mx-auto max-w-md ${card}`}>
        <h1 className="bg-gradient-to-r from-indigo-400 to-fuchsia-400 bg-clip-text text-3xl font-bold text-transparent">
          Quiz
        </h1>
        <input
          value={topic}
          onChange={(e) => setTopic(e.target.value)}
          placeholder="Topic, e.g. Random Forest"
          className="mt-6 w-full rounded-lg border border-white/10 bg-white/5 px-4 py-2 outline-none focus:border-indigo-400"
        />
        <select
          value={difficulty}
          onChange={(e) => setDifficulty(e.target.value)}
          className="mt-4 w-full rounded-lg border border-white/10 bg-slate-900 px-4 py-2"
        >
          <option value="easy">Easy</option>
          <option value="medium">Medium</option>
          <option value="hard">Hard</option>
        </select>
        <button onClick={start} disabled={loading || !topic.trim()} className={`mt-6 ${button}`}>
          {loading ? "Making your quiz..." : "Start quiz"}
        </button>
        {error && <p className="mt-4 text-red-300">{error}</p>}
      </div>
    );
  }

  // Screen 3: final score
  if (index >= quiz.questions.length) {
    return (
      <div className={`fade-up mx-auto max-w-md text-center ${card}`}>
        <h1 className="text-2xl font-bold">Quiz finished</h1>
        <p className="mt-4 text-5xl font-bold text-indigo-300">
          {right} / {quiz.questions.length}
        </p>
        <p className="mt-4 text-slate-300">Suggested next level: {nextLevel}</p>
        <button
          onClick={() => {
            setDifficulty(nextLevel);
            setQuiz(null);
          }}
          className={`mt-6 ${button}`}
        >
          New quiz
        </button>
      </div>
    );
  }

  // Screen 2: one question (key={index} replays the fade-in for every question)
  const q = quiz.questions[index];
  return (
    <div key={index} className={`fade-up mx-auto max-w-2xl ${card}`}>
      <p className="text-sm text-slate-400">
        {quiz.topic} · {quiz.difficulty} · question {index + 1} of {quiz.questions.length}
      </p>
      <h2 className="mt-2 text-xl font-semibold">{q.question}</h2>

      <div className="mt-6 space-y-3">
        {q.options.map((option) => {
          // Green for the right answer, red for a wrong pick, plain before answering
          let color = "border-white/10 hover:border-indigo-400 hover:bg-indigo-500/20";
          if (result && option === result.correct_answer) color = "border-green-400 bg-green-500/20";
          else if (result && option === picked) color = "border-red-400 bg-red-500/20";
          return (
            <button
              key={option}
              onClick={() => choose(option)}
              disabled={result !== null}
              className={`block w-full rounded-lg border px-4 py-3 text-left transition ${color}`}
            >
              {option}
            </button>
          );
        })}
      </div>

      {result && (
        <div className="fade-up mt-6">
          <p className={result.correct ? "font-bold text-green-300" : "font-bold text-red-300"}>
            {result.correct ? "Correct!" : "Not quite."}
          </p>
          <p className="mt-2 text-slate-300">{result.explanation}</p>
          <p className="mt-1 text-sm text-slate-400">Source: page {result.source_page}</p>
          <button onClick={next} className={`mt-4 ${button}`}>
            {index === quiz.questions.length - 1 ? "See results" : "Next question"}
          </button>
        </div>
      )}
      {error && <p className="mt-4 text-red-300">{error}</p>}
    </div>
  );
}