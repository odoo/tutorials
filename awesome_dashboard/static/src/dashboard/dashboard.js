import { Component, computed, signal, useEffect, usePlugin } from "@odoo/owl";
import { browser } from "@web/core/browser/browser";
import { DialogPlugin } from "@web/core/dialog/dialog_plugin";
import { registry } from "@web/core/registry";
import { Layout } from "@web/search/layout";
import { ActionPlugin } from "@web/webclient/actions/action_plugin";
import { ConfigurationDialog } from "./configuration_dialog/configuration_dialog";
import { DashboardItem } from "./dashboard_item/dashboard_item";
import { dashboardItemRegistry } from "./dashboard_items";
import { ReportingPlugin } from "../reporting_plugin";

const STORAGE_KEY = "awesome_dashboard.removed_item_ids";

function loadRemovedIds() {
    const stored = browser.localStorage.getItem(STORAGE_KEY);
    return stored ? JSON.parse(stored) : [];
}

class AwesomeDashboard extends Component {
    static template = "awesome_dashboard.AwesomeDashboard";
    static components = { Layout, DashboardItem };

    action = usePlugin(ActionPlugin);
    dialog = usePlugin(DialogPlugin);
    reporting = usePlugin(ReportingPlugin);

    removedIds = signal(loadRemovedIds());
    items = computed(() =>
        dashboardItemRegistry.items().filter((item) => !this.removedIds().includes(item.id))
    );

    setup() {
        useEffect(() => {
            browser.localStorage.setItem(STORAGE_KEY, JSON.stringify(this.removedIds()));
        });
    }

    openConfiguration() {
        this.dialog.add(ConfigurationDialog, {
            items: dashboardItemRegistry.items(),
            removedIds: this.removedIds,
        });
    }

    openCustomers() {
        this.action.doAction("base.action_partner_form", { viewType: "kanban" });
    }

    openLeads() {
        this.action.doAction({
            type: "ir.actions.act_window",
            name: "All leads",
            res_model: "crm.lead",
            views: [
                [false, "list"],
                [false, "form"],
            ],
        });
    }
}

registry.category("lazy_components").add("awesome_dashboard.AwesomeDashboard", AwesomeDashboard);
