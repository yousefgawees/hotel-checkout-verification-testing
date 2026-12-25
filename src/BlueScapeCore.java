import java.util.ArrayList;
import java.util.List;

/** Extracted billing and release-decision logic, not full room checkout. */
public class BlueScapeCore {
    public static final String[] MENU = {"Sandwich", "Pasta", "Noodles", "Coke"};
    public static class Food {
        public final int itemno, quantity;
        public final float price;
        public Food(int itemno, int quantity) {
            this.itemno = itemno;
            this.quantity = quantity;
            float p;
            switch (itemno) {
                case 1: p = quantity * 50; break;
                case 2: p = quantity * 60; break;
                case 3: p = quantity * 70; break;
                case 4: p = quantity * 30; break;
                default: p = 0;
            }
            this.price = p;
        }
    }
    public static class Bill {
        public final double total;
        public final List<String> items;
        public final boolean released;
        Bill(double total, List<String> items, boolean released) {
            this.total = total;
            this.items = items;
            this.released = released;
        }
    }
    public static Bill checkout(int rtype, List<Food> food, char answer) {
        double total = 0;
        switch (rtype) {
            case 1: total += 4000; break;
            case 2: total += 3000; break;
            case 3: total += 2200; break;
            case 4: total += 1200; break;
            default: throw new IllegalArgumentException("Not valid room type: " + rtype);
        }
        List<String> items = new ArrayList<>();
        for (int k = 0; k < food.size(); k++) {
            Food f = food.get(k);
            total += f.price;
            items.add(MENU[f.itemno - 1]);
        }
        // Decision only: does not modify any room array.
        boolean released = answer == 'y' || answer == 'Y';
        return new Bill(total, items, released);
    }
}
