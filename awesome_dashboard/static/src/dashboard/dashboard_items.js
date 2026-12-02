import { Component, Registry, t } from "@odoo/owl";
import { NumberCard } from "./number_card/number_card";
import { PieChartCard } from "./pie_chart_card/pie_chart_card";

export const dashboardItemRegistry = new Registry({
    name: "awesome_dashboard.items",
    validation: t.object({
        id: t.string(),
        description: t.string(),
        Component: t.constructor(Component),
        size: t.number().optional(),
        props: t.function().optional(),
    }),
});

dashboardItemRegistry
    .addById({
        id: "nb_new_orders",
        description: "The number of new orders, this month",
        Component: NumberCard,
        props: (data) => ({
            title: "Number of new orders this month",
            value: data.nb_new_orders,
        }),
    })
    .addById({
        id: "total_amount",
        description: "The total amount of orders, this month",
        Component: NumberCard,
        props: (data) => ({
            title: "Total amount of new orders this month",
            value: data.total_amount,
        }),
    })
    .addById({
        id: "average_quantity",
        description: "The average number of t-shirts by order",
        Component: NumberCard,
        props: (data) => ({
            title: "Average amount of t-shirt by order this month",
            value: data.average_quantity,
        }),
    })
    .addById({
        id: "nb_cancelled_orders",
        description: "The number of cancelled orders, this month",
        Component: NumberCard,
        props: (data) => ({
            title: "Number of cancelled orders this month",
            value: data.nb_cancelled_orders,
        }),
    })
    .addById({
        id: "average_time",
        description: "The average time (in hours) elapsed between the moment an order is created, and the moment is it sent",
        Component: NumberCard,
        props: (data) => ({
            title: "Average time for an order to go from 'new' to 'sent' or 'cancelled'",
            value: data.average_time,
        }),
    })
    .addById({
        id: "orders_by_size",
        description: "Shirt orders by size",
        Component: PieChartCard,
        size: 2,
        props: (data) => ({
            title: "Shirt orders by size",
            values: data.orders_by_size,
        }),
    });
