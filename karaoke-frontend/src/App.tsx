import { useState } from "react"
import { Header } from "@/components/landing/header"
import { HeroSection } from "@/components/landing/hero-section"
import { UploadSection } from "@/components/landing/upload-section"
import { FeaturesGrid } from "@/components/landing/features"
import { ResultsView } from "@/components/results/results"
import { Footer } from "./components/landing/footer"

interface AnalysisResult {
  success: boolean
  timestamp: string
  mode?: string
  scores: {
    mode?: string
    overall_score: number
    accuracy_percent: number
    avg_error_semitones: number
    abs_error_semitones?: number
    correlation?: number
    rmse_semitones?: number
    total_compared_frames: number
    // Relative mode specific metrics
    direction_accuracy?: number
    interval_correlation?: number
    interval_accuracy?: number
    contour_correlation?: number
    octave_offset?: number
    significant_movements?: number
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
      scoring_mode?: string
      pitch_accuracy: string
      average_pitch_error: string
      pitch_tendency?: string
      melody_correlation?: string
      frames_analyzed: number
      // Relative mode specific
      direction_accuracy?: string
      interval_correlation?: string
      interval_accuracy?: string
      octave_offset?: string
    }
    detailed_insights?: string
  }
  visualization?: string
  ai_powered: boolean
}

export default function Home() {
  const [originalFile, setOriginalFile] = useState<File | null>(null)
  const [userFile, setUserFile] = useState<File | null>(null)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<AnalysisResult | null>(null)
  const [error, setError] = useState<string>("")
  const [scoringMode, setScoringMode] = useState<'relative' | 'absolute'>('relative')

  const handleAnalyze = async (quick = false) => {
    if (!originalFile || !userFile) {
      setError("Please select both audio files")
      return
    }

    if (originalFile.type != "audio/mpeg" && originalFile.type != "audio/wav") {
      setError("Original file must be an MP3 or WAV audio")
      return
    }

    if (userFile.type != "audio/mpeg" && userFile.type != "audio/wav") {
      setError("User file must be an MP3 or WAV audio")
      return
    }

    setLoading(true)
    setError("")
    setResult(null)

    try {
      const formData = new FormData()
      formData.append("original_audio", originalFile)
      formData.append("user_audio", userFile)
      formData.append("mode", scoringMode)

      const endpoint = quick ? "/analyze/quick" : "/analyze"
      const response = await fetch(`${import.meta.env.VITE_API_URL || 'http://localhost:5000'}${endpoint}`, {
        method: "POST",
        body: formData,
      })

      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.error || "Analysis failed")
      }

      const data: AnalysisResult = await response.json()
      setResult(data)
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to analyze. Make sure the backend is running.")
    } finally {
      setLoading(false)
    }
  }

  const handleReset = () => {
    setResult(null)
    setOriginalFile(null)
    setUserFile(null)
    setError("")
  }

  console.log(result)

  return (
    <div className="min-h-screen bg-background">
      <Header />

      <main className="container mx-auto px-4 py-12">
        {!result ? (
          /* Landing Page */
          <div className="max-w-6xl mx-auto space-y-12">
            <HeroSection />
            <div className="w-full max-w-4xl mx-auto">
              <UploadSection
                originalFile={originalFile}
                userFile={userFile}
                loading={loading}
                error={error}
                scoringMode={scoringMode}
                onOriginalFileChange={setOriginalFile}
                onUserFileChange={setUserFile}
                onScoringModeChange={setScoringMode}
                onAnalyze={handleAnalyze}
              />
            </div>
            <FeaturesGrid />
          </div>
        ) : (
          /* Results Page */
          <ResultsView result={result} onReset={handleReset} />
        )}
      </main>
      <Footer />
    </div>
  )
}
