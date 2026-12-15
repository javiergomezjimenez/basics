import { Plugin } from "@opencode/plugin"

const isAcp = process.argv.includes("acp")
let started = false

export default Plugin.define({
  id: "cleanup-sessions",
  async setup(ctx) {
    if (isAcp || started) return
    started = true

    try {
      const page = await ctx.session.list({ limit: 200 })
      const now = Date.now()

      for (const session of page.data) {
        if (session.parentID) continue

        const meta = (session.metadata ?? {}) as Record<string, unknown>
        const memory =
          meta.homeMemoryMaintenance === true &&
          session.time.archived != null &&
          session.time.idle != null &&
          session.outcome != null

        const empty =
          !session.title &&
          session.time.busy == null &&
          session.time.idle == null &&
          session.time.archived == null &&
          now - session.time.created > 60_000

        if (memory || empty) await ctx.session.remove({ sessionID: session.id })
      }
    } catch {
      // Never block startup.
    }
  },
})
