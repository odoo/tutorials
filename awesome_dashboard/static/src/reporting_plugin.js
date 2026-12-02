import { onWillDestroy, Plugin, signal } from "@odoo/owl";
import { rpc } from "@web/core/network/rpc";
import { services } from "@web/core/services";

// 10 minutes in production; set to 5 seconds to test.
const RELOAD_DELAY = 10 * 60 * 1000;

export class ReportingPlugin extends Plugin {
    stats = signal(null);

    setup() {
        this.reload();
        const intervalId = setInterval(() => this.reload(), RELOAD_DELAY);
        onWillDestroy(() => clearInterval(intervalId));
    }

    async reload() {
        const result = await rpc("/awesome_dashboard/statistics");
        this.stats.set(result);
    }
}

services.add(ReportingPlugin);
