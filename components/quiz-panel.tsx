"use client";

import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { cn } from "@/lib/utils";
import type { QuizQuestion } from "@/lib/types";
import { CheckCircle2, XCircle, Trophy } from "lucide-react";

interface QuizPanelProps {
  questions: QuizQuestion[];
}

export function QuizPanel({ questions }: QuizPanelProps) {
  const [answers, setAnswers] = useState<Map<number, number>>(new Map());
  const score = Array.from(answers.entries()).filter(
    ([qIdx, aIdx]) => questions[qIdx]?.correctIndex === aIdx
  ).length;
  const totalAnswered = answers.size;

  const handleAnswer = (questionIndex: number, optionIndex: number) => {
    if (answers.has(questionIndex)) return; // Already answered
    setAnswers((prev) => new Map(prev).set(questionIndex, optionIndex));
  };

  return (
    <div className="space-y-6">
      {/* Score Counter */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Trophy className="w-5 h-5 text-warning" />
          <span className="text-sm font-medium">
            Score:{" "}
            <motion.span
              key={score}
              initial={{ scale: 1.5 }}
              animate={{ scale: 1 }}
              className="text-primary font-bold"
            >
              {score}
            </motion.span>
            <span className="text-muted-foreground">
              {" "}/ {questions.length}
            </span>
          </span>
        </div>
        {totalAnswered === questions.length && (
          <motion.div
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            className={cn(
              "text-sm font-medium px-3 py-1 rounded-full",
              score === questions.length
                ? "bg-success/10 text-success"
                : score >= questions.length / 2
                ? "bg-warning/10 text-warning"
                : "bg-danger/10 text-danger"
            )}
          >
            {score === questions.length
              ? "Perfect!"
              : score >= questions.length / 2
              ? "Good job!"
              : "Keep learning!"}
          </motion.div>
        )}
      </div>

      {/* Questions */}
      <div className="space-y-4">
        {questions.map((q, qIdx) => {
          const answered = answers.has(qIdx);
          const selectedOption = answers.get(qIdx);
          const isCorrect = selectedOption === q.correctIndex;

          return (
            <div
              key={qIdx}
              className="rounded-xl border border-border bg-card p-5 space-y-3"
            >
              <p className="text-sm font-medium">
                <span className="text-muted-foreground mr-2">
                  Q{qIdx + 1}.
                </span>
                {q.question}
              </p>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                {q.options.map((option, oIdx) => {
                  const isSelected = selectedOption === oIdx;
                  const isCorrectOption = q.correctIndex === oIdx;

                  return (
                    <motion.button
                      key={oIdx}
                      onClick={() => handleAnswer(qIdx, oIdx)}
                      disabled={answered}
                      whileTap={!answered ? { scale: 0.98 } : undefined}
                      className={cn(
                        "text-left px-4 py-2.5 rounded-lg text-sm border transition-all",
                        !answered &&
                          "hover:border-primary/50 hover:bg-primary/5 cursor-pointer border-border",
                        answered && isCorrectOption &&
                          "bg-success/10 border-success/30 text-success",
                        answered && isSelected && !isCorrect &&
                          "bg-danger/10 border-danger/30 text-danger",
                        answered && !isSelected && !isCorrectOption &&
                          "opacity-50 border-border"
                      )}
                    >
                      <div className="flex items-center gap-2">
                        {answered && isCorrectOption && (
                          <CheckCircle2 className="w-4 h-4 text-success shrink-0" />
                        )}
                        {answered && isSelected && !isCorrect && (
                          <XCircle className="w-4 h-4 text-danger shrink-0" />
                        )}
                        <span>{option}</span>
                      </div>
                    </motion.button>
                  );
                })}
              </div>

              {/* Explanation */}
              <AnimatePresence>
                {answered && (
                  <motion.div
                    initial={{ height: 0, opacity: 0 }}
                    animate={{ height: "auto", opacity: 1 }}
                    transition={{ duration: 0.2 }}
                    className="overflow-hidden"
                  >
                    <div
                      className={cn(
                        "text-sm p-3 rounded-lg mt-1",
                        isCorrect
                          ? "bg-success/5 text-success border border-success/10"
                          : "bg-danger/5 text-danger border border-danger/10"
                      )}
                    >
                      {q.explanation}
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
          );
        })}
      </div>
    </div>
  );
}
