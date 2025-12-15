import { Sparkles } from "lucide-react"

export function HeroSection() {
  return (
    <div className="grid md:grid-cols-2 gap-12 items-center">
      <div className="text-center md:text-left space-y-6">
        <div className="inline-flex items-center gap-2 bg-primary/10 text-primary px-5 py-2.5 rounded-full text-sm font-semibold border border-primary/20">
          <Sparkles className="w-4 h-4" />
          Powered by Google Gemini AI
        </div>
        <h2 className="text-5xl md:text-6xl font-bold text-balance leading-tight">
          <span className="bg-linear-to-r from-primary via-chart-2 to-primary bg-clip-text text-transparent">
            Perfect Your Voice
          </span>
          <br />
          <span className="text-foreground">with Honest Analysis</span>
        </h2>
        <p className="text-xl text-muted-foreground max-w-2xl text-balance leading-relaxed">
          Upload your karaoke performance and receive detailed, AI-powered feedback on pitch accuracy, melody tracking,
          and vocal technique to help you improve.
        </p>
      </div>
      <div className="relative">
        <div className="absolute inset-0 bg-linear-to-tr from-primary/20 to-chart-2/20 rounded-2xl blur-3xl" />
        <img
          src="/hero.png"
          alt="Singer performing karaoke"
          className="relative rounded-2xl shadow-2xl border border-border/50 w-full h-auto"
        />
      </div>
    </div>
  )
}
