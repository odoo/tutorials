import { Plugin, signal, onWillDestroy } from "@odoo/owl";
import { services } from "@web/core/services";
import { rpc } from "@web/core/network/rpc";

export class ReportingPlugin extends Plugin {
    stats = signal(null);

    async loadStatistics() {
        this.stats.set(await rpc("/awesome_dashboard/statistics"));
    }

    setup() {
        this.loadStatistics();
        const intervalId = setInterval(this.loadStatistics.bind(this), 1000 * 60 * 10);
        onWillDestroy(() => clearInterval(intervalId));
    }
}

services.add(ReportingPlugin);