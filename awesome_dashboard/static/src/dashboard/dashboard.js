import {Component, onWillStart, useState} from "@odoo/owl";
import {registry} from "@web/core/registry";
import {Layout} from "@web/search/layout";
import {useService} from "@web/core/utils/hooks";
import {DashboardItem} from "../dashboard_item/dashboard_item";
import {ConfigurationDialog} from "./configuration_dialog/configuration_dialog";
import {_t} from "@web/core/l10n/translation";
import {user} from "@web/core/user";


class AwesomeDashboard extends Component {
    static template = "awesome_dashboard.AwesomeDashboard";
    static components = {Layout, DashboardItem}

    setup() {
        this.action = useService("action")
        this.dialog = useService("dialog")
        this.orm = useService("orm");
        this.statistics = useState(useService("awesome_dashboard.statistics"));
        this.items = registry.category("awesome_dashboard").getAll()
        this.state = useState({
            disabledItems: []
        })
        onWillStart(async () => {
            const [userData] = await this.orm.read(
                "res.users",
                [user.userId],
                ["awesome_dashboard_disabled_items"]
            )
            this.state.disabledItems = userData?.awesome_dashboard_disabled_items || [];
        })
    }

    get visibleItems() {
        return this.items.filter((item) => !this.state.disabledItems.includes(item.id))
    }

    openConfiguration() {
        this.dialog.add(ConfigurationDialog, {
            items: this.items,
            disabledItems: this.state.disabledItems,
            onApplyConfiguration: this.updateConfiguration.bind(this)
        })
    }

    async updateConfiguration(newDisabledItems) {
        this.state.disabledItems = newDisabledItems
        await this.orm.write("res.users", [user.userId], {
            awesome_dashboard_disabled_items: newDisabledItems
        })
    }

    openLeads() {
        this.action.doAction({
            type: 'ir.actions.act_window',
            name: _t('CRM Leads'),
            target: 'current',
            res_model: 'crm.lead',
            views: [[false, 'form']],
        });
    }

    openCustomers() {
        this.action.doAction("base.action_partner_form", {viewType: 'kanban'});
    }
}

registry.category("lazy_components").add("AwesomeDashboard", AwesomeDashboard);
