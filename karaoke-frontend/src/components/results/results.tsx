"use client"

import { Button } from "@/components/ui/button"
import { ArrowLeft } from "lucide-react"
import { ScoreCard } from "./score"
import { InsightsCard } from "./insights"
import { StrengthsWeaknesses } from "./strengths"
import { FeedbackCard } from "./feedback"
import { SuggestionsCard } from "./suggestions"
import { MetricsCard } from "./metrics"
import { VisualizationCard } from "./visualization"

interface AnalysisResult {
  success: boolean
  timestamp: string
  scores: {
    overall_score: number
    accuracy_percent: number
    avg_error_semitones: number
    abs_error_semitones: number
    correlation: number
    rmse_semitones: number
    total_compared_frames: number
  }
  interpretation: {
    overall_assessment: string
    performance_level: string
    overall_score: string
    feedback: string[]
    suggestions: string[]
    strengths: string[]
    weaknesses: string[]
    detailed_metrics: {
      pitch_accuracy: string
      average_pitch_error: string
      pitch_tendency: string
      melody_correlation: string
      frames_analyzed: number
    }
    detailed_insights?: string
  }
  visualization?: string
  ai_powered: boolean
}

interface ResultsViewProps {
  result: AnalysisResult
  onReset: () => void
}

export function ResultsView({ result, onReset }: ResultsViewProps) {
  return (
    <div className="max-w-6xl mx-auto space-y-8">
      {/* Header with Back Button */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-4xl font-bold text-foreground">Your Performance Analysis</h2>
          <p className="text-muted-foreground text-lg mt-1">
            {result.ai_powered ? "Analyzed with Google Gemini AI" : "Rule-based analysis"}
          </p>
        </div>
        <Button variant="outline" onClick={onReset} className="border-2 h-11 px-5 font-semibold bg-transparent">
          <ArrowLeft className="w-4 h-4 mr-2" />
          Analyze Another
        </Button>
      </div>

      {/* Score Card */}
      <ScoreCard
        performanceLevel={result.interpretation.performance_level}
        overallScore={result.interpretation.overall_score}
        overallAssessment={result.interpretation.overall_assessment}
      />

      {/* AI Insights */}
      {result.interpretation.detailed_insights && <InsightsCard insights={result.interpretation.detailed_insights} />}

      {/* Strengths and Weaknesses */}
      <StrengthsWeaknesses strengths={result.interpretation.strengths} weaknesses={result.interpretation.weaknesses} />

      {/* Feedback */}
      <FeedbackCard feedback={result.interpretation.feedback} />

      {/* Suggestions */}
      <SuggestionsCard suggestions={result.interpretation.suggestions} />

      {/* Metrics */}
      <MetricsCard metrics={result.interpretation.detailed_metrics} />

      {/* Visualization */}
      {result.visualization && <VisualizationCard visualization={result.visualization} />}
    </div>
  )
}
