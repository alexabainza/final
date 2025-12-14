import { LineChart } from "lucide-react"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"

interface VisualizationCardProps {
  visualization: string
}

export function VisualizationCard({ visualization }: VisualizationCardProps) {
  return (
    <Card className="border-2 shadow-lg">
      <CardHeader>
        <CardTitle className="flex items-center gap-2 text-xl">
          <div className="p-2 bg-primary/10 rounded-lg">
            <LineChart className="w-5 h-5 text-primary" />
          </div>
          Visual Analysis
        </CardTitle>
        <CardDescription className="text-base">
          Pitch comparison over time showing your performance against the original
        </CardDescription>
      </CardHeader>
      <CardContent>
        <img
          src={`data:image/png;base64,${visualization}`}
          alt="Performance Analysis Chart"
          className="w-full rounded-xl border-2 border-border shadow-sm"
        />
      </CardContent>
    </Card>
  )
}
