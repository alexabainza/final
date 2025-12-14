import { Sparkles } from "lucide-react"
import { Badge } from "@/components/ui/badge"

export function Header() {
  return (
    <header className="border-b bg-card/50 backdrop-blur-md sticky top-0 z-50 shadow-sm">
      <div className="container mx-auto px-4 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <img src="/logo.svg" alt="Tono Check Logo" className="w-10 h-10" />
            <div>
              <h1 className="text-2xl font-bold text-foreground">Tono Check</h1>
              <p className="text-xs text-muted-foreground">AI-Powered Vocal Analysis</p>
            </div>
          </div>
          <Badge variant="secondary" className="flex items-center gap-1.5 bg-primary/10 text-primary border-primary/20">
            <Sparkles className="w-3.5 h-3.5" />
            Gemini AI
          </Badge>
        </div>
      </div>
    </header>
  )
}
