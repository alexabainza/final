import { MessageSquare } from "lucide-react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"

interface FeedbackCardProps {
  feedback: string[]
}

export function FeedbackCard({ feedback }: FeedbackCardProps) {
  return (
    <Card className="border-2 shadow-lg">
      <CardHeader>
        <CardTitle className="flex items-center gap-2 text-xl">
          <div className="p-2 bg-primary/10 rounded-lg">
            <MessageSquare className="w-5 h-5 text-primary" />
          </div>
          Detailed Feedback
        </CardTitle>
      </CardHeader>
      <CardContent>
        <ul className="space-y-4">
          {feedback.map((fb, idx) => (
            <li key={idx} className="flex gap-3">
              <span className="shrink-0 flex items-center justify-center w-6 h-6 rounded-full bg-primary/10 text-primary font-bold text-sm">
                {idx + 1}
              </span>
              <span className="text-muted-foreground leading-relaxed">{fb}</span>
            </li>
          ))}
        </ul>
      </CardContent>
    </Card>
  )
}
