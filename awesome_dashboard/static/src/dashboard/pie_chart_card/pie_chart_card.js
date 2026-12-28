import {Component} from "@odoo/owl";
import {PieChart} from "../../pie_chart/pie_chart";
import {_t} from "@web/core/l10n/translation";
import {useService} from "@web/core/utils/hooks";

export class PieChartCard extends Component {
    static template = "awesome_dashboard.PieChartCard";
    static components = {PieChart}
    static props = {
        label: String,
        values: Object
    }

    setup() {
        this.action = useService("action");
    }

    onPieClick(size) {
        this.action.doAction({
            type: "ir.actions.act_window",
            name: _t("Orders - Size %s", size.toUpperCase()),
            res_model: "crm.lead",
            views: [
                [false, "list"],
                [false, "form"],
            ],
        });
    }
}
