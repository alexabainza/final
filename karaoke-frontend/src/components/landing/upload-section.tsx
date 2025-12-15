"use client"
import { Upload, Music, Mic2, Sparkles, Target, TrendingUp } from "lucide-react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"

interface UploadSectionProps {
  originalFile: File | null
  userFile: File | null
  loading: boolean
  error: string
  scoringMode: 'relative' | 'absolute'
  onOriginalFileChange: (file: File | null) => void
  onUserFileChange: (file: File | null) => void
  onScoringModeChange: (mode: 'relative' | 'absolute') => void
  onAnalyze: (quick: boolean) => void
}

export function UploadSection({
  originalFile,
  userFile,
  loading,
  error,
  scoringMode,
  onOriginalFileChange,
  onUserFileChange,
  onScoringModeChange,
  onAnalyze,
}: UploadSectionProps) {
  return (
    <Card className="border-2 shadow-lg">
      <CardHeader>
        <CardTitle className="flex items-center gap-2 text-xl">
          <Upload className="w-5 h-5 text-primary" />
          Upload Your Audio Files
        </CardTitle>
        <CardDescription className="text-base">
          Select the original song and your karaoke performance to begin analysis
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-6">
        {/* Original Song */}
        <div className="space-y-3">
          <label className="text-sm font-semibold flex items-center gap-2 text-foreground">
            <Music className="w-4 h-4 text-primary" />
            Original Song (Reference Audio)
          </label>
          <div className="relative">
            <input
              title="Original Song"
              type="file"
              accept=".mp3, .wav, audio/mpeg, audio/wav"
              onChange={(e) => onOriginalFileChange(e.target.files?.[0] || null)}
              className="block w-full text-sm text-muted-foreground
                file:mr-4 file:py-3 file:px-5
                file:rounded-lg file:border-0
                file:text-sm file:font-semibold
                file:bg-primary file:text-primary-foreground
                hover:file:bg-primary/90 file:transition-colors
                cursor-pointer disabled:cursor-not-allowed disabled:opacity-60 border-2 border-dashed border-border hover:border-primary/50 rounded-xl p-6 bg-muted/30 transition-colors"
              disabled={loading}
            />
            {originalFile && <p className="mt-2 text-sm text-primary font-medium">✓ Selected: {originalFile.name}</p>}
          </div>
        </div>

        {/* Karaoke Performance */}
        <div className="space-y-3">
          <label className="text-sm font-semibold flex items-center gap-2 text-foreground">
            <Mic2 className="w-4 h-4 text-primary" />
            Your Karaoke Performance
          </label>
          <div className="relative">
            <input
              title="User Cover"
              type="file"
              accept=".mp3, .wav, audio/mpeg, audio/wav"
              onChange={(e) => onUserFileChange(e.target.files?.[0] || null)}
              className="block w-full text-sm text-muted-foreground
                file:mr-4 file:py-3 file:px-5
                file:rounded-lg file:border-0
                file:text-sm file:font-semibold
                file:bg-primary file:text-primary-foreground
                hover:file:bg-primary/90 file:transition-colors
                cursor-pointer disabled:cursor-not-allowed disabled:opacity-60 border-2 border-dashed border-border hover:border-primary/50 rounded-xl p-6 bg-muted/30 transition-colors"
              disabled={loading}
            />
            {userFile && <p className="mt-2 text-sm text-primary font-medium">✓ Selected: {userFile.name}</p>}
          </div>
        </div>

        {/* Scoring Mode Selection */}
        <div className="space-y-3 pt-2">
          <label className="text-sm font-semibold flex items-center gap-2 text-foreground">
            <Target className="w-4 h-4 text-primary" />
            Scoring Mode
          </label>
          <div className="grid gap-3">
            {/* Relative Mode */}
            <label className={`relative flex items-start gap-3 p-4 rounded-lg border-2 cursor-pointer transition-all ${
              scoringMode === 'relative'
                ? 'border-primary bg-primary/5 shadow-sm'
                : 'border-border hover:border-primary/50 bg-muted/30'
            }`}>
              <input
                type="radio"
                name="scoringMode"
                value="relative"
                checked={scoringMode === 'relative'}
                onChange={(e) => onScoringModeChange(e.target.value as 'relative' | 'absolute')}
                className="mt-1 h-4 w-4 text-primary focus:ring-primary disabled:cursor-not-allowed disabled:opacity-60"
                disabled={loading}
              />
              <div className="flex-1">
                <div className="flex items-center gap-2">
                  <TrendingUp className="w-4 h-4 text-primary" />
                  <span className="font-semibold text-foreground">Relative Mode</span>
                  <span className="text-xs px-2 py-0.5 rounded-full bg-primary/10 text-primary font-medium">Recommended</span>
                </div>
                <p className="text-sm text-muted-foreground mt-1">
                  Focuses on melodic contour and pitch changes. Perfect if you sing in a different octave than the original.
                  Evaluates how well you follow the melody's ups and downs.
                </p>
              </div>
            </label>

            {/* Absolute Mode */}
            <label className={`relative flex items-start gap-3 p-4 rounded-lg border-2 cursor-pointer transition-all ${
              scoringMode === 'absolute'
                ? 'border-primary bg-primary/5 shadow-sm'
                : 'border-border hover:border-primary/50 bg-muted/30'
            }`}>
              <input
                type="radio"
                name="scoringMode"
                value="absolute"
                checked={scoringMode === 'absolute'}
                onChange={(e) => onScoringModeChange(e.target.value as 'relative' | 'absolute')}
                className="mt-1 h-4 w-4 text-primary focus:ring-primary disabled:cursor-not-allowed disabled:opacity-60"
                disabled={loading}
              />
              <div className="flex-1">
                <div className="flex items-center gap-2">
                  <Target className="w-4 h-4 text-primary" />
                  <span className="font-semibold text-foreground">Absolute Mode</span>
                </div>
                <p className="text-sm text-muted-foreground mt-1">
                  Traditional pitch-perfect scoring. Requires matching exact notes and octaves.
                  Choose this for stricter replication criteria and perfect pitch assessment.
                </p>
              </div>
            </label>
          </div>
        </div>

        {/* Error Message */}
        {error && (
          <div className="bg-destructive/10 text-destructive px-4 py-3 rounded-lg text-sm border border-destructive/20">
            <strong className="font-semibold">Error:</strong> {error}
          </div>
        )}


        {loading ? (
          <div className="text-center py-8 space-y-3">
            <div className="inline-block animate-spin rounded-full h-12 w-12 border-4 border-primary border-t-transparent"></div>
            <div>
              <p className="text-foreground font-medium">Analyzing your performance with AI...</p>
              <p className="text-sm text-muted-foreground mt-1">This may take a minute. Please wait.</p>
            </div>
          </div>
        ) : (
          <div className="flex gap-3 pt-2">
            <Button
              onClick={() => onAnalyze(false)}
              disabled={!originalFile || !userFile || loading}
              className="flex-1 h-12 text-base font-semibold"
              size="lg"
            >
              <Sparkles className="w-4 h-4 mr-2" />
              Full AI Analysis
            </Button>
            <Button
              onClick={() => onAnalyze(true)}
              disabled={!originalFile || !userFile || loading}
              variant="outline"
              size="lg"
              className="h-12 px-6 text-base font-semibold border-2"
            >
              Quick Analysis
            </Button>
          </div>
        )}
      </CardContent>
    </Card>
  )
}
