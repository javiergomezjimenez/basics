const plugin = require("@opencode/plugin")

module.exports = plugin.defineApp((ctx) => {
  task.spawn(async () => {
    const server = ctx.services.Server

    // The local server may still be starting; wait for it, then clean up once.
    for (let attempt = 0; attempt < 120; attempt++) {
      const res = await server.RequestAsync("GET", "/api/session?limit=200").catch(() => null)
      if (!res || !res.ok || !res.json) {
        await task.wait(1)
        continue
      }

      const sessions = Array.isArray(res.json) ? res.json : res.json.data || []
      const now = Date.now()

      for (const session of sessions) {
        if (session.parentID || session.parentId) continue

        const time = session.time || {}
        const empty =
          !session.title &&
          session.outcome == null &&
          time.busy == null &&
          time.idle == null &&
          time.archived == null &&
          now - time.created > 60_000

        if (!empty) continue

        await server
          .RequestAsync("DELETE", "/api/session/" + encodeURIComponent(session.id))
          .catch(() => null)
      }
      return
    }
  })
})
