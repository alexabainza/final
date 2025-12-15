"use client"
import { Upload, Music, Mic2, Sparkles } from "lucide-react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"

interface UploadSectionProps {
  originalFile: File | null
  userFile: File | null
  loading: boolean
  error: string
  onOriginalFileChange: (file: File | null) => void
  onUserFileChange: (file: File | null) => void
  onAnalyze: (quick: boolean) => void
}

export function UploadSection({
  originalFile,
  userFile,
  loading,
  error,
  onOriginalFileChange,
  onUserFileChange,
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
                cursor-pointer border-2 border-dashed border-border hover:border-primary/50 rounded-xl p-6 bg-muted/30 transition-colors"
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
                cursor-pointer border-2 border-dashed border-border hover:border-primary/50 rounded-xl p-6 bg-muted/30 transition-colors"
            />
            {userFile && <p className="mt-2 text-sm text-primary font-medium">✓ Selected: {userFile.name}</p>}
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
