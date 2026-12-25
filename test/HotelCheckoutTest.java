import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import static org.junit.jupiter.api.Assertions.*;

public class HotelCheckoutTest {
    private static List<BlueScapeCore.Food> food(BlueScapeCore.Food... f) {
        return new ArrayList<>(Arrays.asList(f));
    }
    @Test
    @DisplayName("T1 valid order and release")
    void t1() {
        BlueScapeCore.Bill b = BlueScapeCore.checkout(1,
            food(new BlueScapeCore.Food(1,2), new BlueScapeCore.Food(4,1)), 'y');
        assertEquals(4130.0, b.total, 0.001);
        assertEquals(Arrays.asList("Sandwich", "Coke"), b.items);
        assertTrue(b.released);
    }
    @Test
    @DisplayName("T2 type 4, empty list, no release")
    void t2() {
        BlueScapeCore.Bill b = BlueScapeCore.checkout(4, food(), 'n');
        assertEquals(1200.0, b.total, 0.001);
        assertTrue(b.items.isEmpty());
        assertFalse(b.released);
    }
    @Test
    @DisplayName("T3 menu edges and capital Y")
    void t3() {
        BlueScapeCore.Bill b = BlueScapeCore.checkout(2,
            food(new BlueScapeCore.Food(1,1), new BlueScapeCore.Food(4,1)), 'Y');
        assertEquals(3080.0, b.total, 0.001);
        assertEquals(Arrays.asList("Sandwich", "Coke"), b.items);
        assertTrue(b.released);
    }
    @Test
    @DisplayName("T4 invalid room types and unchanged input")
    void t4() {
        List<BlueScapeCore.Food> input = food(new BlueScapeCore.Food(1,1));
        List<BlueScapeCore.Food> before = new ArrayList<>(input);
        for (int type : new int[]{0,5}) {
            IllegalArgumentException e = assertThrows(IllegalArgumentException.class,
                () -> BlueScapeCore.checkout(type, input, 'y'));
            assertEquals("Not valid room type: " + type, e.getMessage());
            assertEquals(before, input);
        }
    }
    @Test
    @DisplayName("T5 invalid item numbers and unchanged input")
    void t5() {
        for (int item : new int[]{0,5}) {
            List<BlueScapeCore.Food> input = food(new BlueScapeCore.Food(item,1));
            List<BlueScapeCore.Food> before = new ArrayList<>(input);
            assertThrows(ArrayIndexOutOfBoundsException.class,
                () -> BlueScapeCore.checkout(1, input, 'y'));
            assertEquals(before, input);
            assertEquals(item, input.get(0).itemno);
            assertEquals(1, input.get(0).quantity);
            assertEquals(0.0, input.get(0).price, 0.001);
        }
    }
    @Test
    @DisplayName("T6 null list and successful subsequent call")
    void t6() {
        assertThrows(NullPointerException.class,
            () -> BlueScapeCore.checkout(1, null, 'y'));
        BlueScapeCore.Bill b = BlueScapeCore.checkout(2, food(), 'Y');
        assertEquals(3000.0, b.total, 0.001);
        assertTrue(b.items.isEmpty());
        assertTrue(b.released);
    }
    @Test
    @DisplayName("T7 cheapest item and invalid confirmation")
    void t7() {
        BlueScapeCore.Bill b = BlueScapeCore.checkout(3,
            food(new BlueScapeCore.Food(4,1)), 'x');
        assertEquals(2230.0, b.total, 0.001);
        assertEquals(Arrays.asList("Coke"), b.items);
        assertFalse(b.released);
    }
    @Test
    @DisplayName("T8 Pasta and Noodles prices and names")
    void t8() {
        BlueScapeCore.Bill b = BlueScapeCore.checkout(2,
            food(new BlueScapeCore.Food(2,2), new BlueScapeCore.Food(3,1)), 'N');
        assertEquals(3190.0, b.total, 0.001);
        assertEquals(Arrays.asList("Pasta", "Noodles"), b.items);
        assertFalse(b.released);
    }
}
