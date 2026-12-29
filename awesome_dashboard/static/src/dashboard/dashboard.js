import { Component, onWillStart, useState } from "@odoo/owl";
import { Layout } from "@web/search/layout";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { DashboardItem } from "./dashboard_item/dashboard_item";
import { user } from "@web/core/user";
import { PieChartCard } from "./dashboard_item/piechart_card/piechart_card";
import { DashboardDialog } from "./dashboard_dialog/dashboard_dialog";

export class AwesomeDashboard extends Component {
    static components = { Layout, DashboardItem, PieChartCard };
    static template = "awesome_dashboard.AwesomeDashboard";
    setup() {
        this.action = useService("action");
        this.statisticsService = useService("awesome_dashboard.statistics");
        this.dialog = useService("dialog");
        const { statistics, ready } = this.statisticsService.loadStatistics();

        this.items = registry.category("awesome_dashboard").get('dashboard_items');
        const removedIds = user.settings.removed_ids || [];
        this.itemsMap = useState(Object.fromEntries(
            this.items.map((item) => [item.id, !removedIds.includes(item.id)])
        ));
        this.statistics = useState(statistics);

        onWillStart(() => ready);
    }
    openCustomers() {
        this.action.doAction("base.action_partner_form");
    }
    openLeads() {
        this.action.doAction({
            type: "ir.actions.act_window",
            name: "Leads",
            res_model: "crm.lead",
            views: [
                [false, "list"],
                [false, "form"]
            ],
        });
    }
    openDashboardCardConfig() {
        this.dialog.add(DashboardDialog, {
            itemsMap: this.itemsMap,
            onApply: this.updateDashboardItemCards.bind(this),
        });
    }
    updateDashboardItemCards(itemsMap) {
        Object.assign(this.itemsMap, itemsMap);
    }
}

registry.category("lazy_components").add("AwesomeDashboard", AwesomeDashboard);
