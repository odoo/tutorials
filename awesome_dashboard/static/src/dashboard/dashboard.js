import { Component, usePlugin, signal, useProps, t } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { Layout } from "@web/search/layout";
import { dashboardItems } from "./dashboard_items";
import { DashboardItem } from "./dashboard_item";
import { Dialog } from "@web/core/dialog/dialog";
import { CheckBox } from "@web/core/checkbox/checkbox";
import { ActionPlugin } from "@web/webclient/actions/action_plugin";
import { ReportingPlugin } from "./reporting_plugin";
import { DialogPlugin } from "@web/core/dialog/dialog_plugin";


class AwesomeDashboard extends Component {
    static template = "awesome_dashboard.AwesomeDashboard";
    static components = { Layout, DashboardItem };

    action = usePlugin(ActionPlugin);
    reporting = usePlugin(ReportingPlugin);
    dialog = usePlugin(DialogPlugin);

    items = dashboardItems.items;

    invisibleItems = signal.Array(window.localStorage.getItem("invisibleItems").split(",") || '[]');

    openCustomerView() {
        this.action.doAction('base.action_partner_form', { viewType: 'kanban'});
    }

    openLeads() {
        this.action.doAction({
            type: "ir.actions.act_window",
            name: "All leads",
            res_model: "crm.lead",
            views: [
                [false, "list"],
                [false, "form"],
            ]
        })
    }

    openSettings() {
        this.dialog.add(SettingsDialog, {
            items: this.items(),
            invisibleItems: this.invisibleItems(),
            updateSettings: this.updateSettings.bind(this),
        })
    }

    updateSettings(invisibleItems) {
        this.invisibleItems.set(invisibleItems);
        window.localStorage.setItem("invisibleItems", invisibleItems);
    }
}

class SettingsDialog extends Component {
    static template = "awesome_dashboard.SettingsDialog";
    static components = { Dialog, CheckBox };

    props = useProps({
        items: t.array(),
        invisibleItems: t.array(),
        updateSettings: t.function(),
        close: t.function(),
    });

    items = this.props.items.map((item) => ({ ...item, visible: signal(!this.props.invisibleItems.includes(item.id)) }));

    onDone() {
        this.props.updateSettings(this.items.filter((item) => !item.visible()).map((item) => item.id));
        this.props.close();
    }
}

registry.category("lazy_components").add("AwesomeDashboard", AwesomeDashboard);
