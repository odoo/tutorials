import { reactive } from "@odoo/owl";
import { rpc } from "@web/core/network/rpc";
import { registry } from "@web/core/registry";
import { memoize } from "@web/core/utils/functions";

const statisticsService = {
    start() {
        function startStatistics() {
            const statistics = reactive({});

            async function refresh() {
                const data = await rpc("/awesome_dashboard/statistics");
                Object.assign(statistics, data)
            }
            const ready = refresh()
            setInterval(refresh, 10000);
            return { statistics, ready };
        }
        return { loadStatistics: memoize(startStatistics) };
    }
};

registry.category("services").add("awesome_dashboard.statistics", statisticsService);