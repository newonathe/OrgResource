package edu.orgresource.extended.service;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.io.ByteArrayInputStream;
import java.nio.charset.StandardCharsets;
import java.util.List;

import org.junit.jupiter.api.Test;

import edu.orgresource.extended.api.C1ApiException;

class CpxCsvInputTest {
    private static final String HEADER = String.join(",", CpxCsvInput.HEADER);

    @Test
    void readsBomCrLfAndQuotedFieldsWithoutReorderingRows() {
        var rows = parse("\uFEFF" + HEADER + "\r\n\"Chairs, set\",REUSABLE,10,,item,Seating,,\"A \"\"quoted\"\" note\"\r\n");
        assertEquals(List.of(List.of("Chairs, set", "REUSABLE", "10", "", "item", "Seating", "", "A \"quoted\" note")), rows);
        assertEquals("nested\nnote", parse(HEADER + "\nItem,CONSUMABLE,0,,,,,\"nested\nnote\"").getFirst().getLast());
    }

    @Test
    void refusesExtraColumnsMalformedQuotesBomInsideAndUnboundedInputs() {
        for (String row : List.of("Item,REUSABLE,1,,,,,,extra", "\"Item,REUSABLE,1,,,,,", "I\"tem,REUSABLE,1,,,,,",
                "\"Item\" x,REUSABLE,1,,,,,", "I\uFEFFtem,REUSABLE,1,,,,,", "Item,REUSABLE,1,,,,,\r")) {
            assertThrows(C1ApiException.class, () -> parse(HEADER + "\n" + row), row);
        }
        assertThrows(C1ApiException.class, () -> parse(HEADER + "\n" + "Item,REUSABLE,1,,,,,\n".repeat(1001)));
        var size = assertThrows(C1ApiException.class, () -> CpxCsvInput.read(new ByteArrayInputStream(new byte[CpxCsvInput.MAX_BYTES + 1])));
        assertEquals(413, size.getStatus());
        assertThrows(C1ApiException.class, () -> CpxCsvInput.read(new ByteArrayInputStream(new byte[] {(byte) 0xc3, 0x28})));
    }

    private static List<List<String>> parse(String input) {
        return CpxCsvInput.read(new ByteArrayInputStream(input.getBytes(StandardCharsets.UTF_8)));
    }
}
