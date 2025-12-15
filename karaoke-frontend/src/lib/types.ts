export interface AnalysisResult {
  success: boolean
  timestamp: string
  mode?: string
  scores: {
    mode?: string
    overall_score: number
    accuracy_percent: number
    avg_error_semitones: number
    abs_error_semitones: number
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
