import { project } from "../postgres.mjs";
export function fixture(settings) {
  const sampled = new Set();
  return {
    label: "Lab export",
    now: () => new Date().toISOString(),
    choice: Object.freeze({
      schema: "Reporting",
      table: "Orders",
      view: "notes",
      label: "Public notes",
      columns: [
        { id: "note", label: "Note" },
        { id: "area", label: "Area" },
      ],
      projections: [["note"], ["note", "area"]],
    }),
    rows: [
      {
        tenant: "red",
        key: "101",
        note: "Cedar",
        area: "East",
        secret: "excluded",
      },
      { tenant: "red", key: "102", note: "Café. Orchid.", area: "West" },
      { tenant: "red", key: "103", note: "Fern", area: "West" },
      { tenant: "blue", key: "102", note: "blue sentinel", area: "East" },
    ],
    disposed: false,
    dispose() {
      sampled.clear();
      this.frames.length = 0;
      this.disposed = true;
      return this.fault.closed !== false && this.fault.rollback !== false;
    },
    frames: [],
    indexed: [],
    reportIndex(metrics) {
      this.indexed.push(metrics);
    },
    wait: async () => {},
    fault: {},
    stop(signal) {
      return signal.aborted;
    },
    clock: () => performance.now(),
    arm(ms, fire) {
      this.timer = { ms, fire };
      const timeout = setTimeout(fire, ms);
      return () => clearTimeout(timeout);
    },
    async execute(op, request, signal) {
      await this.wait(signal);
      signal.throwIfAborted();
      const reply = await this.observe(op, request);
      return {
        exit: 0,
        closed: true,
        rollback: true,
        frames: [JSON.stringify(reply)],
        ...this.fault,
      };
    },
    async observe(op, request) {
      this.calls.push(op);
      const view = this.visible ? this.choice.view : null;
      const data = request
        ? project(
            this.rows.filter((row) => row.tenant === "red"),
            { ...request, sampled },
          )
        : { view };
      this.frames.push(data);
      this.after();
      return data;
    },
    rights: new Set([
      "test",
      "discover",
      "scan",
      "sample",
      "index",
      "read",
      "count",
      "compare",
      "retire",
    ]),
    calls: [],
    visible: true,
    approved: true,
    pinned: true,
    allowlisted: true,
    readOnly: true,
    rowPolicy: true,
    current: true,
    audit: true,
    epoch: 1,
    after: () => {},
    ...settings,
  };
}
