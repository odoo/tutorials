import { NumberCard } from "./number_card/number_card";
import { PieChartCard } from "./piechart_card/piechart_card";
import { registry } from "@web/core/registry";
import { _t } from "@web/core/l10n/translation";


const items = [
    {
        id: "average_quantity",
        description: _t("Average amount of t-shirt by order this month"),
        Component: NumberCard,
        props: (data) => ({
            title: _t("Average amount of t-shirt by order this month"),
            value: data.average_quantity
        }),
    },
    {
        id: "average_time",
        description: _t("Average time for an order to go from 'new' to 'sent' or 'cancelled'"),
        Component: NumberCard,
        props: (data) => ({
            title: _t("Average time for an order to go from 'new' to 'sent' or 'cancelled'"),
            value: data.average_time
        }),
    },
    {
        id: "nb_new_orders",
        description: _t("Number of new orders this month"),
        Component: NumberCard,
        props: (data) => ({
            title: _t("Number of new orders this month"),
            value: data.nb_new_orders
        }),
    },
    {
        id: "nb_cancelled_orders",
        description: _t("Number of cancelled orders this month"),
        Component: NumberCard,
        props: (data) => ({
            title: _t("Number of cancelled orders this month"),
            value: data.nb_cancelled_orders
        }),
    },
    {
        id: "total_amount",
        description: _t("Total amount of new orders this month"),
        Component: NumberCard,
        props: (data) => ({
            title: _t("Total amount of new orders this month"),
            value: data.total_amount
        }),
    },
    {
        id: "orders_by_size",
        description: _t("Total amount of orders this month By Size"),
        Component: PieChartCard,
        size: 2,
        props: (data) => ({
            title: _t("Total amount of orders this month By Size"),
            data: data.orders_by_size
        }),
    },
]

registry.category("awesome_dashboard").add("dashboard_items", items);
