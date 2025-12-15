export function Footer() {
  const currentYear = new Date().getFullYear()

  return (
    <footer className="border-t border-border/40 bg-muted/30 mt-16">
      <div className="container mx-auto px-4 py-8">
        <div className="flex flex-col md:flex-row items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <img src="/logo.svg" alt="Tono Check Logo" className="w-8 h-8" />
            <span className="text-sm text-muted-foreground">&copy; {currentYear} Tono Check. All rights reserved.</span>
          </div>
          <div className="text-sm text-muted-foreground">AI-Powered Karaoke Analysis</div>
        </div>
      </div>
    </footer>
  )
}
