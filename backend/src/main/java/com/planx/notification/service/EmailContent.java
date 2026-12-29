package com.planx.notification.service;

/** The texts of one e-mail. The HTML and the plain-text version are both made from this. */
record EmailContent(String subject, String greeting, String text, String buttonLabel, String link, String note) {

    /** For mail programs that don't show HTML. */
    String asPlainText() {
        return """
                %s

                %s

                %s:
                %s

                %s

                Diese E-Mail wurde automatisch von PlanX gesendet.
                """
            .formatted(greeting, text, buttonLabel, link, note);
    }

}
