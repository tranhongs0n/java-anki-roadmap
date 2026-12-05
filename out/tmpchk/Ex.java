import java.lang.reflect.Parameter;

class Ex {
    void greet(String name, int age) { }
    static void show() throws Exception {
        for (Parameter p : Ex.class.getDeclaredMethod("greet", String.class, int.class).getParameters()) {
            System.out.println(p.isNamePresent() ? p.getName() : "arg" + p.getIndex());
        }
    }
}
