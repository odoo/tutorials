import {Component, usePlugin, signal, useProps, t} from "@odoo/owl";
import {registry} from "@web/core/registry";
import {Layout} from "@web/search/layout";
import {ActionPlugin} from "@web/webclient/actions/action_plugin";
import {DashboardItem} from "./dashboard_item";
import {ReportingPlugin} from "./reporting_plugin";
import {dashboardItems} from "./dashboard_items";
import {DialogPlugin} from "@web/core/dialog/dialog_plugin";
import {Dialog} from "@web/core/dialog/dialog";
import {CheckBox} from "@web/core/checkbox/checkbox";

class AwesomeDashboard extends Component {
    static components = {DashboardItem, Layout};
    static template = "awesome_dashboard.AwesomeDashboard";

    disabledItems = signal(window.localStorage.getItem("disabledDashboardItems")?.split(",") || []);

    updateConfiguration(newDisabledItems) {
        this.disabledItems.set(newDisabledItems);
        window.localStorage.setItem("disabledDashboardItems", newDisabledItems);
    }

    action = usePlugin(ActionPlugin);
    reporting = usePlugin(ReportingPlugin);
    dialog = usePlugin(DialogPlugin);
    items = dashboardItems.items;

    openConfiguration() {
        this.dialog.add(ConfigurationDialog, {
            items: this.items(),
            disabledItems: this.disabledItems(),
            onUpdateConfiguration: this.updateConfiguration.bind(this),
        });
    }

    openCustomerView() {
        this.action.doAction("base.action_partner_form");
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

class ConfigurationDialog extends Component {
    static template = "awesome_dashboard.ConfigurationDialog";

    static components = {Dialog, CheckBox};

    props = useProps({
        items: t.array(),
        disabledItems: t.array(),
        onUpdateConfiguration: t.function(),
        close: t.function(),
    });

    items = this.props.items;
    disabledItems = signal(this.props.disabledItems);

    isEnabled(item) {
        return !this.disabledItems().includes(item.id);
    }

    done() {
        this.props.close();
    }

    onChange(checked, item) {
        const disabled = new Set(this.disabledItems());
        if (checked) {
            disabled.delete(item.id);
        } else {
            disabled.add(item.id);
        }

        const newDisabledItems = [...disabled];
        this.disabledItems.set(newDisabledItems);
        this.props.onUpdateConfiguration(newDisabledItems);
    }
}

registry.category("lazy_components").add("AwesomeDashboard", AwesomeDashboard);
