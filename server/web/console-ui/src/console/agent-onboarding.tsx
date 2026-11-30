import zisoPortraitUrl from "@/assets/ziso.svg";

/** The empty chat state displays the Ziso eye mark. */
export function AgentOnboarding() {
  return <img src={zisoPortraitUrl} alt="Ziso" className="size-20 rounded-full shadow-lg ring-1 ring-teal-500/40" />;
}

export const setupPrompt = "";
