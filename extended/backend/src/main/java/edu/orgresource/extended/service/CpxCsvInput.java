package edu.orgresource.extended.service;

import java.io.IOException;
import java.io.InputStream;
import java.nio.ByteBuffer;
import java.nio.charset.CharacterCodingException;
import java.nio.charset.CodingErrorAction;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;

import edu.orgresource.extended.api.C1ApiException;

final class CpxCsvInput {
    static final int MAX_BYTES = 1024 * 1024;
    static final int MAX_ROWS = 1000;
    static final List<String> HEADER = List.of("name", "type", "quantity", "department", "unit", "category", "location", "description");

    private CpxCsvInput() { }

    static List<List<String>> read(InputStream input) {
        if (input == null) throw invalid("Include a CSV file.");
        try (input) {
            byte[] bytes = input.readNBytes(MAX_BYTES + 1);
            if (bytes.length > MAX_BYTES) throw new C1ApiException(413, "CSV_TOO_LARGE", "The CSV must be at most 1 MiB.");
            String text = StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT)
                    .onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(bytes)).toString();
            if (text.startsWith("\uFEFF")) text = text.substring(1);
            return parse(text);
        } catch (CharacterCodingException invalid) {
            throw invalid("The CSV file must use UTF-8.");
        } catch (IOException failed) {
            throw invalid("The CSV file could not be read.");
        }
    }

    private static List<List<String>> parse(String text) {
        List<List<String>> rows = new ArrayList<>();
        List<String> row = new ArrayList<>();
        StringBuilder value = new StringBuilder();
        boolean quoted = false;
        boolean closedQuote = false;
        for (int index = 0; index < text.length(); index++) {
            char next = text.charAt(index);
            if (next == '\0' || next == '\uFEFF') throw invalid("The CSV contains a prohibited character.");
            if (quoted) {
                if (next != '"') value.append(next);
                else if (index + 1 < text.length() && text.charAt(index + 1) == '"') {
                    value.append('"');
                    index++;
                } else {
                    quoted = false;
                    closedQuote = true;
                }
            } else if (next == ',' || next == '\n' || next == '\r') {
                addValue(row, value);
                closedQuote = false;
                if (next != ',') {
                    if (next == '\r') {
                        if (index + 1 == text.length() || text.charAt(index + 1) != '\n')
                            throw invalid("Use CRLF or LF line endings.");
                        index++;
                    }
                    addRow(rows, row);
                }
            } else if (closedQuote) {
                throw invalid("A closing quote must be followed by a delimiter.");
            } else if (next == '"') {
                if (!value.isEmpty()) throw invalid("Malformed quoted CSV field.");
                quoted = true;
            } else value.append(next);
        }
        if (quoted) throw invalid("The CSV contains an unclosed quote.");
        if (!row.isEmpty() || !value.isEmpty() || closedQuote) {
            addValue(row, value);
            addRow(rows, row);
        }
        if (rows.isEmpty() || !rows.getFirst().equals(HEADER))
            throw invalid("The CSV headers must be name,type,quantity,department,unit,category,location,description.");
        if (rows.size() == 1) throw invalid("Include at least one resource row.");
        return rows.subList(1, rows.size());
    }

    private static void addValue(List<String> row, StringBuilder value) {
        if (row.size() == HEADER.size()) throw invalid("Each CSV row must have eight columns.");
        row.add(value.toString());
        value.setLength(0);
    }

    private static void addRow(List<List<String>> rows, List<String> row) {
        if (row.size() != HEADER.size()) throw invalid("Each CSV row must have eight columns.");
        if (rows.size() > MAX_ROWS) throw invalid("The CSV must have at most 1000 resource rows.");
        rows.add(List.copyOf(row));
        row.clear();
    }

    private static C1ApiException invalid(String message) {
        return new C1ApiException(400, "INVALID_CSV", message);
    }
}
