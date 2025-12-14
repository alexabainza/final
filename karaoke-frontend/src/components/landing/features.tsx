import { Mic2, TrendingUp, Sparkles, Waves, Zap, Music } from "lucide-react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"

export function FeaturesGrid() {
  return (
    <div className="grid md:grid-cols-3 gap-6 mt-16">
      <Card className="border-2 hover:border-primary/50 transition-all duration-300 hover:scale-105 hover:shadow-lg">
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-lg">
            <div className="p-2 bg-primary/10 rounded-lg">
              <Mic2 className="w-5 h-5 text-primary" />
            </div>
            Pitch Analysis
          </CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-muted-foreground leading-relaxed">
            Advanced pitch detection analyzes every note you sing and compares it to the original track with precision.
          </p>
        </CardContent>
      </Card>

      <Card className="border-2 hover:border-primary/50 transition-all duration-300 hover:scale-105 hover:shadow-lg">
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-lg">
            <div className="p-2 bg-success/10 rounded-lg">
              <TrendingUp className="w-5 h-5 text-success" />
            </div>
            Honest Insights
          </CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-muted-foreground leading-relaxed">
            Get truthful, detailed feedback on your strengths and areas for improvement to accelerate your progress.
          </p>
        </CardContent>
      </Card>

      <Card className="border-2 hover:border-primary/50 transition-all duration-300 hover:scale-105 hover:shadow-lg">
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-lg">
            <div className="p-2 bg-chart-2/10 rounded-lg">
              <Sparkles className="w-5 h-5 text-chart-2" />
            </div>
            AI-Powered Coach
          </CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-muted-foreground leading-relaxed">
            Google Gemini AI provides personalized, context-aware vocal coaching tailored to your performance.
          </p>
        </CardContent>
      </Card>

      <Card className="border-2 hover:border-primary/50 transition-all duration-300 hover:scale-105 hover:shadow-lg">
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-lg">
            <div className="p-2 bg-chart-3/10 rounded-lg">
              <Waves className="w-5 h-5 text-chart-3" />
            </div>
            Signal Processing
          </CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-muted-foreground leading-relaxed">
            Powered by advanced signals and systems concepts for accurate frequency analysis and waveform comparison.
          </p>
        </CardContent>
      </Card>

      <Card className="border-2 hover:border-primary/50 transition-all duration-300 hover:scale-105 hover:shadow-lg">
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-lg">
            <div className="p-2 bg-chart-4/10 rounded-lg">
              <Zap className="w-5 h-5 text-chart-4" />
            </div>
            Flexible Analysis
          </CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-muted-foreground leading-relaxed">
            Choose between quick analysis for instant feedback or full analysis for comprehensive insights and coaching.
          </p>
        </CardContent>
      </Card>

      <Card className="border-2 hover:border-primary/50 transition-all duration-300 hover:scale-105 hover:shadow-lg">
        <CardHeader>
          <CardTitle className="flex items-center gap-2 text-lg">
            <div className="p-2 bg-chart-5/10 rounded-lg">
              <Music className="w-5 h-5 text-chart-5" />
            </div>
            Universal Support
          </CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-muted-foreground leading-relaxed">
            Works with most songs and genres - from pop ballads to rock anthems, analyze any performance you record.
          </p>
        </CardContent>
      </Card>
    </div>
  )
}
