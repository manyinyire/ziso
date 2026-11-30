import zisoUrl from "@/assets/ziso.svg";

/** The hero: the eye symbol above the wordmark. */
export function ZisoHero({ className }: { className?: string }) {
  return (
    <div className={`flex flex-col items-center gap-3 ${className ?? ""}`}>
      <img src={zisoUrl} alt="Ziso" className="w-36 rounded-2xl" />
      <span className="font-heading text-2xl font-semibold tracking-tight text-foreground">Ziso</span>
    </div>
  );
}
