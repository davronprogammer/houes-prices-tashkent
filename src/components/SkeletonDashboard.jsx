export default function SkeletonDashboard() {
  return (
    <div className="animate-pulse space-y-5">
      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        {Array.from({ length: 4 }).map((_, index) => (
          <div key={index} className="glass-panel h-40 rounded-[28px] border border-white/8 bg-white/5" />
        ))}
      </div>
      <div className="grid gap-4 lg:grid-cols-[320px_minmax(0,1fr)]">
        <div className="glass-panel h-[540px] rounded-[28px] border border-white/8 bg-white/5" />
        <div className="grid gap-4">
          <div className="glass-panel h-[360px] rounded-[28px] border border-white/8 bg-white/5" />
          <div className="grid gap-4 xl:grid-cols-2">
            <div className="glass-panel h-[320px] rounded-[28px] border border-white/8 bg-white/5" />
            <div className="glass-panel h-[320px] rounded-[28px] border border-white/8 bg-white/5" />
          </div>
        </div>
      </div>
    </div>
  );
}
