import { Plugin, signal, onWillDestroy } from "@odoo/owl";
import { rpc } from "@web/core/network/rpc";
import { services } from "@web/core/services";

export class ReportingPlugin extends Plugin {

    stats = signal(null);

    setup() {
        this.loadStatistics()
        const intervalId = setInterval(() => this.loadStatistics(), 10 * 60 * 1000);
        onWillDestroy(() => clearInterval(intervalId));
    }

    async loadStatistics() {
        const data = await rpc("/awesome_dashboard/statistics", {}, { cache: true });
        this.stats.set(data);
    }
}

services.add(ReportingPlugin)
