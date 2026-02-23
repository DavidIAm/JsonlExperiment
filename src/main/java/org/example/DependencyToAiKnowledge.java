package org.example;

import com.github.javaparser.StaticJavaParser;
import com.github.javaparser.ast.CompilationUnit;
import com.github.javaparser.ast.body.MethodDeclaration;
import com.google.gson.JsonObject;
import java.io.*;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;

public class DependencyToAiKnowledge {

    public static void main(String[] args) throws Exception {
        File sourceDir = new File("target/sources-dependencies");
        File[] jars = sourceDir.listFiles((dir, name) -> name.endsWith(".jar"));

        if (jars != null) {
            for (File jar : jars) {
                processJar(jar);
            }
        }
    }

    private static void processJar(File jarFile) throws IOException {
        try (ZipInputStream zis = new ZipInputStream(new FileInputStream(jarFile))) {
            ZipEntry entry;
            while ((entry = zis.getNextEntry()) != null) {
                if (entry.getName().endsWith(".java")) {
                    // Read the file content from the JAR stream
                    byte[] buffer = zis.readAllBytes();
                    String content = new String(buffer);

                    try {
                        CompilationUnit cu = StaticJavaParser.parse(content);
                        extractMethods(cu, jarFile.getName(), entry.getName());
                    } catch (Exception e) {
                        // Skip files that fail to parse (e.g., partial source files)
                    }
                }
            }
        }
    }

    private static void extractMethods(CompilationUnit cu, String jarName, String filePath) {
        cu.findAll(MethodDeclaration.class).forEach(method -> {
            JsonObject record = new JsonObject();
            JsonObject meta = new JsonObject();

            // The Text: The actual logic the AI will use to "understand"
            record.addProperty("text", method.toString());

            // The Structured Metadata: The "Address" of the code
            meta.addProperty("library", jarName);
            meta.addProperty("file", filePath);
            meta.addProperty("method", method.getNameAsString());
            meta.addProperty("signature", method.getDeclarationAsString());

            record.add("metadata", meta);
            System.out.println(record.toString());
        });
    }
}
