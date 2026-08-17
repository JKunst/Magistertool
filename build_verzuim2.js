const fs = require('fs');

const data = JSON.parse('{"Ahmed Loubani":[{"date":"2026-06-23","code":"ZI","time":"08:25","colStart":27,"subject":"ckv - Nws - H4C","period":"1e uur"},{"date":"2026-06-23","code":"ZI","time":"09:10","colStart":72,"subject":"ckv - Nws - H4C","period":"2e uur"},{"date":"2026-06-22","code":"ZI","time":"13:45","colStart":347,"subject":"","period":"7e uur"},{"date":"2026-06-22","code":"ZI","time":"14:45","colStart":407,"subject":"","period":""},{"date":"2026-06-12","code":"SI","time":"09:10","colStart":72,"subject":"","period":"2e uur"},{"date":"2026-06-12","code":"SI","time":"09:55","colStart":117,"subject":"","period":"3e uur"},{"date":"2026-06-10","code":"L","time":"08:25","colStart":27,"subject":"","period":"1e uur"},{"date":"2026-06-08","code":"AO","time":"09:55","colStart":117,"subject":"","period":"3e uur"},{"date":"2026-06-08","code":"AO","time":"11:00","colStart":182,"subject":"","period":"4e uur"},{"date":"2026-06-08","code":"AO","time":"11:45","colStart":227,"subject":"","period":"5e uur"},{"date":"2026-06-02","code":"L","time":"09:55","colStart":117,"subject":"","period":"3e uur"},{"date":"2026-06-02","code":"BV","time":"13:00","colStart":302,"subject":"","period":"6e uur"},{"date":"2026-06-01","code":"ZI","time":"13:45","colStart":347,"subject":"","period":"7e uur"},{"date":"2026-06-01","code":"ZI","time":"14:45","colStart":407,"subject":"","period":""}],"Mickey Albers":[{"date":"2026-06-23","code":"A","time":"11:45","colStart":227,"subject":"na - Ter - h4na2","period":"5e uur"},{"date":"2026-06-11","code":"L","time":"08:25","colStart":27,"subject":"","period":"1e uur"},{"date":"2026-06-11","code":"SP","time":"09:55","colStart":117,"subject":"","period":"3e uur"},{"date":"2026-06-10","code":"SP","time":"13:00","colStart":302,"subject":"","period":"6e uur"},{"date":"2026-06-10","code":"SP","time":"13:45","colStart":347,"subject":"","period":"7e uur"},{"date":"2026-06-09","code":"SP","time":"09:55","colStart":117,"subject":"","period":"3e uur"},{"date":"2026-06-09","code":"SP","time":"11:45","colStart":227,"subject":"","period":"5e uur"},{"date":"2026-06-04","code":"SP","time":"08:25","colStart":27,"subject":"","period":"1e uur"},{"date":"2026-06-04","code":"SP","time":"09:55","colStart":117,"subject":"","period":"3e uur"},{"date":"2026-06-02","code":"ZI","time":"08:25","colStart":27,"subject":"","period":"1e uur"},{"date":"2026-06-02","code":"ZI","time":"09:10","colStart":72,"subject":"","period":"2e uur"},{"date":"2026-06-02","code":"ZI","time":"11:45","colStart":227,"subject":"","period":"5e uur"},{"date":"2026-06-02","code":"ZI","time":"13:00","colStart":302,"subject":"","period":"6e uur"},{"date":"2026-06-02","code":"ZI","time":"15:30","colStart":452,"subject":"","period":""},{"date":"2026-06-01","code":"L","time":"09:55","colStart":117,"subject":"","period":"3e uur"},{"date":"2026-06-01","code":"SP","time":"13:00","colStart":302,"subject":"","period":"6e uur"}],"Emre Arslan":[{"date":"2026-06-12","code":"SP","time":"11:45","colStart":227,"subject":"","period":"5e uur"},{"date":"2026-06-11","code":"ZI","time":"08:25","colStart":27,"subject":"","period":"1e uur"},{"date":"2026-06-11","code":"ZI","time":"09:10","colStart":72,"subject":"","period":"2e uur"},{"date":"2026-06-11","code":"ZI","time":"09:55","colStart":117,"subject":"","period":"3e uur"},{"date":"2026-06-11","code":"ZI","time":"11:00","colStart":182,"subject":"","period":"4e uur"},{"date":"2026-06-11","code":"ZI","time":"13:00","colStart":302,"subject":"","period":"6e uur"},{"date":"2026-06-11","code":"ZI","time":"13:45","colStart":347,"subject":"","period":"7e uur"},{"date":"2026-06-09","code":"ZI","time":"08:25","colStart":27,"subject":"","period":"1e uur"},{"date":"2026-06-09","code":"ZI","time":"09:10","colStart":72,"subject":"","period":"2e uur"},{"date":"2026-06-09","code":"ZI","time":"09:55","colStart":117,"subject":"","period":"3e uur"},{"date":"2026-06-09","code":"ZI","time":"11:00","colStart":182,"subject":"","period":"4e uur"},{"date":"2026-06-09","code":"ZI","time":"11:45","colStart":227,"subject":"","period":"5e uur"},{"date":"2026-06-09","code":"ZI","time":"13:00","colStart":302,"subject":"","period":"6e uur"},{"date":"2026-06-09","code":"ZI","time":"15:30","colStart":452,"subject":"","period":""},{"date":"2026-06-08","code":"ZI","time":"09:55","colStart":117,"subject":"","period":"3e uur"},{"date":"2026-06-05","code":"ZI","time":"09:10","colStart":72,"subject":"","period":"2e uur"},{"date":"2026-06-05","code":"ZI","time":"09:55","colStart":117,"subject":"","period":"3e uur"},{"date":"2026-06-05","code":"ZI","time":"11:45","colStart":227,"subject":"","period":"5e uur"},{"date":"2026-06-05","code":"ZI","time":"13:45","colStart":347,"subject":"","period":"7e uur"},{"date":"2026-06-05","code":"ZI","time":"14:45","colStart":407,"subject":"","period":""},{"date":"2026-06-04","code":"ZI","time":"08:25","colStart":27,"subject":"","period":"1e uur"},{"date":"2026-06-04","code":"ZI","time":"09:10","colStart":72,"subject":"","period":"2e uur"},{"date":"2026-06-04","code":"ZI","time":"09:55","colStart":117,"subject":"","period":"3e uur"},{"date":"2026-06-04","code":"ZI","time":"11:00","colStart":182,"subject":"","period":"4e uur"},{"date":"2026-06-04","code":"ZI","time":"11:45","colStart":227,"subject":"","period":"5e uur"},{"date":"2026-06-04","code":"ZI","time":"13:00","colStart":302,"subject":"","period":"6e uur"},{"date":"2026-06-01","code":"BR","time":"13:00","colStart":302,"subject":"","period":"6e uur"}],"Stijn Barkema":[{"date":"2026-06-23","code":"TA","time":"09:55","colStart":117,"subject":"en - Qlm - H4C","period":"3e uur"},{"date":"2026-06-23","code":"TA","time":"11:00","colStart":182,"subject":"en - Qlm - H4C","period":"4e uur"},{"date":"2026-06-23","code":"SP","time":"11:45","colStart":227,"subject":"na - Ter - h4na2","period":"5e uur"},{"date":"2026-06-23","code":"A","time":"13:45","colStart":347,"subject":"na - Ter - h4na2","period":"5e uur"},{"date":"2026-06-22","code":"SP","time":"09:10","colStart":72,"subject":"","period":"2e uur"},{"date":"2026-06-22","code":"TA","time":"11:45","colStart":227,"subject":"","period":"5e uur"},{"date":"2026-06-22","code":"SP","time":"13:00","colStart":302,"subject":"","period":"6e uur"},{"date":"2026-06-12","code":"SP","time":"09:10","colStart":72,"subject":"","period":"2e uur"},{"date":"2026-06-12","code":"SP","time":"09:55","colStart":117,"subject":"","period":"3e uur"},{"date":"2026-06-12","code":"SP","time":"11:45","colStart":227,"subject":"","period":"5e uur"},{"date":"2026-06-12","code":"SP","time":"13:00","colStart":302,"subject":"","period":"6e uur"},{"date":"2026-06-12","code":"SP","time":"13:45","colStart":347,"subject":"","period":"7e uur"},{"date":"2026-06-12","code":"TA","time":"14:45","colStart":407,"subject":"","period":""},{"date":"2026-06-11","code":"SP","time":"11:00","colStart":182,"subject":"","period":"4e uur"},{"date":"2026-06-10","code":"SC","time":"09:55","colStart":117,"subject":"","period":"3e uur"},{"date":"2026-06-09","code":"TA","time":"08:25","colStart":27,"subject":"","period":"1e uur"},{"date":"2026-06-09","code":"TA","time":"09:10","colStart":72,"subject":"","period":"2e uur"},{"date":"2026-06-09","code":"TA","time":"09:55","colStart":117,"subject":"","period":"3e uur"},{"date":"2026-06-09","code":"TA","time":"11:00","colStart":182,"subject":"","period":"4e uur"},{"date":"2026-06-09","code":"SP","time":"13:00","colStart":302,"subject":"","period":"6e uur"},{"date":"2026-06-09","code":"TA","time":"13:45","colStart":347,"subject":"","period":"7e uur"},{"date":"2026-06-09","code":"SP","time":"15:30","colStart":452,"subject":"","period":""},{"date":"2026-06-08","code":"SC","time":"08:25","colStart":27,"subject":"","period":"1e uur"},{"date":"2026-06-08","code":"SC","time":"09:10","colStart":72,"subject":"","period":"2e uur"},{"date":"2026-06-08","code":"SC","time":"11:45","colStart":227,"subject":"","period":"5e uur"},{"date":"2026-06-08","code":"SC","time":"13:00","colStart":302,"subject":"","period":"6e uur"},{"date":"2026-06-05","code":"SP","time":"09:10","colStart":72,"subject":"","period":"2e uur"},{"date":"2026-06-05","code":"SP","time":"09:55","colStart":117,"subject":"","period":"3e uur"},{"date":"2026-06-05","code":"SP","time":"11:45","colStart":227,"subject":"","period":"5e uur"},{"date":"2026-06-05","code":"SP","time":"13:00","colStart":302,"subject":"","period":"6e uur"},{"date":"2026-06-05","code":"SP","time":"13:45","colStart":347,"subject":"","period":"7e uur"},{"date":"2026-06-05","code":"TA","time":"14:45","colStart":407,"subject":"","period":""},{"date":"2026-06-04","code":"TA","time":"08:25","colStart":27,"subject":"","period":"1e uur"},{"date":"2026-06-04","code":"TA","time":"09:10","colStart":72,"subject":"","period":"2e uur"},{"date":"2026-06-04","code":"SP","time":"11:00","colStart":182,"subject":"","period":"4e uur"},{"date":"2026-06-04","code":"SP","time":"11:45","colStart":227,"subject":"","period":"5e uur"},{"date":"2026-06-02","code":"TA","time":"09:55","colStart":117,"subject":"","period":"3e uur"},{"date":"2026-06-02","code":"TA","time":"11:00","colStart":182,"subject":"","period":"4e uur"},{"date":"2026-06-02","code":"SP","time":"13:45","colStart":347,"subject":"","period":"7e uur"},{"date":"2026-06-01","code":"SP","time":"08:25","colStart":27,"subject":"","period":"1e uur"},{"date":"2026-06-01","code":"SP","time":"09:10","colStart":72,"subject":"","period":"2e uur"},{"date":"2026-06-01","code":"TA","time":"11:45","colStart":227,"subject":"","period":"5e uur"}],"Markus ter Beek":[{"date":"2026-06-12","code":"L","time":"14:45","colStart":407,"subject":"","period":""},{"date":"2026-06-11","code":"SI","time":"11:00","colStart":182,"subject":"","period":"4e uur"},{"date":"2026-06-08","code":"BV","time":"08:25","colStart":27,"subject":"","period":"1e uur"}],"Zo\\u00eb-Li de Bos":[{"date":"2026-06-23","code":"SP","time":"09:55","colStart":117,"subject":"na - Ter - h4na2","period":"5e uur"},{"date":"2026-06-23","code":"SP","time":"11:00","colStart":182,"subject":"na - Ter - h4na2","period":"5e uur"},{"date":"2026-06-22","code":"ZI","time":"08:25","colStart":27,"subject":"","period":"1e uur"},{"date":"2026-06-22","code":"ZI","time":"09:10","colStart":72,"subject":"","period":"2e uur"},{"date":"2026-06-22","code":"ZI","time":"09:55","colStart":117,"subject":"","period":"3e uur"},{"date":"2026-06-22","code":"ZI","time":"11:00","colStart":182,"subject":"","period":"4e uur"},{"date":"2026-06-22","code":"ZI","time":"11:45","colStart":227,"subject":"","period":"5e uur"},{"date":"2026-06-22","code":"ZI","time":"13:00","colStart":302,"subject":"","period":"6e uur"},{"date":"2026-06-22","code":"ZI","time":"14:45","colStart":407,"subject":"","period":""},{"date":"2026-06-22","code":"ZI","time":"15:30","colStart":452,"subject":"","period":""},{"date":"2026-06-10","code":"AO","time":"08:25","colStart":27,"subject":"","period":"1e uur"},{"date":"2026-06-10","code":"AO","time":"09:55","colStart":117,"subject":"","period":"3e uur"},{"date":"2026-06-10","code":"BO","time":"13:00","colStart":302,"subject":"","period":"6e uur"},{"date":"2026-06-10","code":"BO","time":"13:45","colStart":347,"subject":"","period":"7e uur"},{"date":"2026-06-08","code":"ZI","time":"08:25","colStart":27,"subject":"","period":"1e uur"},{"date":"2026-06-08","code":"ZI","time":"09:10","colStart":72,"subject":"","period":"2e uur"},{"date":"2026-06-08","code":"ZI","time":"09:55","colStart":117,"subject":"","period":"3e uur"},{"date":"2026-06-08","code":"ZI","time":"11:00","colStart":182,"subject":"","period":"4e uur"},{"date":"2026-06-08","code":"ZI","time":"11:45","colStart":227,"subject":"","period":"5e uur"},{"date":"2026-06-05","code":"ZI","time":"09:10","colStart":72,"subject":"","period":"2e uur"},{"date":"2026-06-05","code":"ZI","time":"09:55","colStart":117,"subject":"","period":"3e uur"},{"date":"2026-06-05","code":"ZI","time":"11:45","colStart":227,"subject":"","period":"5e uur"},{"date":"2026-06-05","code":"ZI","time":"13:00","colStart":302,"subject":"","period":"6e uur"},{"date":"2026-06-04","code":"ZI","time":"08:25","colStart":27,"subject":"","period":"1e uur"},{"date":"2026-06-04","code":"ZI","time":"09:10","colStart":72,"subject":"","period":"2e uur"},{"date":"2026-06-04","code":"ZI","time":"11:00","colStart":182,"subject":"","period":"4e uur"},{"date":"2026-06-04","code":"ZI","time":"11:45","colStart":227,"subject":"","period":"5e uur"},{"date":"2026-06-04","code":"ZI","time":"13:00","colStart":302,"subject":"","period":"6e uur"},{"date":"2026-06-02","code":"ZI","time":"09:55","colStart":117,"subject":"","period":"3e uur"},{"date":"2026-06-02","code":"ZI","time":"11:00","colStart":182,"subject":"","period":"4e uur"},{"date":"2026-06-02","code":"ZI","time":"13:00","colStart":302,"subject":"","period":"6e uur"},{"date":"2026-06-02","code":"ZI","time":"15:30","colStart":452,"subject":"","period":""}],"Naphtali Buenk":[{"date":"2026-06-11","code":"BO","time":"13:45","colStart":347,"subject":"","period":"7e uur"},{"date":"2026-06-04","code":"L","time":"08:25","colStart":27,"subject":"","period":"1e uur"}],"Daan Dijkman":[{"date":"2026-06-22","code":"BO","time":"09:55","colStart":117,"subject":"","period":"3e uur"},{"date":"2026-06-22","code":"BO","time":"11:00","colStart":182,"subject":"","period":"4e uur"},{"date":"2026-06-22","code":"BO","time":"13:00","colStart":302,"subject":"","period":"6e uur"},{"date":"2026-06-12","code":"ZI","time":"11:00","colStart":182,"subject":"","period":"4e uur"},{"date":"2026-06-12","code":"ZI","time":"11:45","colStart":227,"subject":"","period":"5e uur"},{"date":"2026-06-12","code":"ZI","time":"13:45","colStart":347,"subject":"","period":"7e uur"},{"date":"2026-06-12","code":"ZI","time":"14:45","colStart":407,"subject":"","period":""},{"date":"2026-06-09","code":"BO","time":"15:30","colStart":452,"subject":"","period":""},{"date":"2026-06-05","code":"BO","time":"13:45","colStart":347,"subject":"","period":"7e uur"},{"date":"2026-06-05","code":"BO","time":"14:45","colStart":407,"subject":"","period":""}],"David van den Eijnden":[{"date":"2026-06-12","code":"L","time":"14:45","colStart":407,"subject":"","period":""}],"Floris Gieben":[{"date":"2026-06-12","code":"SI","time":"13:00","colStart":302,"subject":"","period":"6e uur"},{"date":"2026-06-08","code":"BV","time":"08:25","colStart":27,"subject":"","period":"1e uur"},{"date":"2026-06-05","code":"ZI","time":"11:00","colStart":182,"subject":"","period":"4e uur"},{"date":"2026-06-05","code":"ZI","time":"11:45","colStart":227,"subject":"","period":"5e uur"},{"date":"2026-06-05","code":"ZI","time":"13:00","colStart":302,"subject":"","period":"6e uur"},{"date":"2026-06-04","code":"ZI","time":"08:25","colStart":27,"subject":"","period":"1e uur"},{"date":"2026-06-04","code":"ZI","time":"09:10","colStart":72,"subject":"","period":"2e uur"},{"date":"2026-06-04","code":"ZI","time":"09:55","colStart":117,"subject":"","period":"3e uur"},{"date":"2026-06-04","code":"ZI","time":"11:00","colStart":182,"subject":"","period":"4e uur"},{"date":"2026-06-04","code":"ZI","time":"11:45","colStart":227,"subject":"","period":"5e uur"},{"date":"2026-06-04","code":"ZI","time":"13:00","colStart":302,"subject":"","period":"6e uur"},{"date":"2026-06-02","code":"ZI","time":"11:00","colStart":182,"subject":"","period":"4e uur"},{"date":"2026-06-02","code":"ZI","time":"11:45","colStart":227,"subject":"","period":"5e uur"},{"date":"2026-06-02","code":"ZI","time":"13:00","colStart":302,"subject":"","period":"6e uur"},{"date":"2026-06-02","code":"ZI","time":"15:30","colStart":452,"subject":"","period":""}],"Vigo Hoebee":[{"date":"2026-06-04","code":"L","time":"08:25","colStart":27,"subject":"","period":"1e uur"},{"date":"2026-06-02","code":"L","time":"08:25","colStart":27,"subject":"","period":"1e uur"},{"date":"2026-06-01","code":"SA","time":"09:55","colStart":117,"subject":"","period":"3e uur"},{"date":"2026-06-01","code":"SA","time":"11:00","colStart":182,"subject":"","period":"4e uur"}],"Fenneke van de Kamp":[{"date":"2026-06-23","code":"AO","time":"14:45","colStart":407,"subject":"fa - Blf - h4fa2","period":"7e uur"},{"date":"2026-06-09","code":"SI","time":"14:45","colStart":407,"subject":"","period":""},{"date":"2026-06-02","code":"AO","time":"08:25","colStart":27,"subject":"","period":"1e uur"},{"date":"2026-06-02","code":"AO","time":"09:10","colStart":72,"subject":"","period":"2e uur"},{"date":"2026-06-02","code":"AO","time":"09:55","colStart":117,"subject":"","period":"3e uur"},{"date":"2026-06-02","code":"AO","time":"11:00","colStart":182,"subject":"","period":"4e uur"},{"date":"2026-06-02","code":"AO","time":"11:45","colStart":227,"subject":"","period":"5e uur"},{"date":"2026-06-02","code":"AO","time":"13:00","colStart":302,"subject":"","period":"6e uur"},{"date":"2026-06-02","code":"AO","time":"14:45","colStart":407,"subject":"","period":""},{"date":"2026-06-02","code":"AO","time":"15:30","colStart":452,"subject":"","period":""}],"Dafne Krijnen":[{"date":"2026-06-23","code":"ZI","time":"09:55","colStart":117,"subject":"fa - Blf - h4fa2","period":"7e uur"},{"date":"2026-06-23","code":"ZI","time":"11:00","colStart":182,"subject":"fa - Blf - h4fa2","period":"7e uur"},{"date":"2026-06-23","code":"ZI","time":"11:45","colStart":227,"subject":"fa - Blf - h4fa2","period":"7e uur"},{"date":"2026-06-23","code":"ZI","time":"13:00","colStart":302,"subject":"fa - Blf - h4fa2","period":"7e uur"},{"date":"2026-06-23","code":"ZI","time":"13:45","colStart":347,"subject":"fa - Blf - h4fa2","period":"7e uur"},{"date":"2026-06-23","code":"ZI","time":"14:45","colStart":407,"subject":"fa - Blf - h4fa2","period":"7e uur"},{"date":"2026-06-23","code":"ZI","time":"15:30","colStart":452,"subject":"fa - Blf - h4fa2","period":"7e uur"},{"date":"2026-06-22","code":"ZI","time":"08:25","colStart":27,"subject":"","period":"1e uur"},{"date":"2026-06-22","code":"ZI","time":"09:10","colStart":72,"subject":"","period":"2e uur"},{"date":"2026-06-22","code":"ZI","time":"13:00","colStart":302,"subject":"","period":"6e uur"},{"date":"2026-06-22","code":"ZI","time":"14:45","colStart":407,"subject":"","period":""}],"Thymen Lefeber":[{"date":"2026-06-22","code":"SP","time":"09:55","colStart":117,"subject":"","period":"3e uur"},{"date":"2026-06-22","code":"SP","time":"11:00","colStart":182,"subject":"","period":"4e uur"},{"date":"2026-06-12","code":"SC","time":"09:10","colStart":72,"subject":"","period":"2e uur"},{"date":"2026-06-11","code":"SI","time":"08:25","colStart":27,"subject":"","period":"1e uur"},{"date":"2026-06-09","code":"SI","time":"15:30","colStart":452,"subject":"","period":""},{"date":"2026-06-02","code":"SI","time":"09:55","colStart":117,"subject":"","period":"3e uur"}],"Solomon Messay":[{"date":"2026-06-23","code":"TA","time":"09:55","colStart":117,"subject":"fa - Blf - h4fa2","period":"7e uur"},{"date":"2026-06-23","code":"TA","time":"11:00","colStart":182,"subject":"fa - Blf - h4fa2","period":"7e uur"},{"date":"2026-06-23","code":"TA","time":"13:45","colStart":347,"subject":"fa - Blf - h4fa2","period":"7e uur"},{"date":"2026-06-22","code":"TA","time":"08:25","colStart":27,"subject":"","period":"1e uur"},{"date":"2026-06-22","code":"TA","time":"09:10","colStart":72,"subject":"","period":"2e uur"},{"date":"2026-06-22","code":"TA","time":"09:55","colStart":117,"subject":"","period":"3e uur"},{"date":"2026-06-22","code":"TA","time":"11:00","colStart":182,"subject":"","period":"4e uur"},{"date":"2026-06-22","code":"TA","time":"14:45","colStart":407,"subject":"","period":""},{"date":"2026-06-19","code":"ZI","time":"09:00","colStart":62,"subject":"","period":""},{"date":"2026-06-18","code":"ZI","time":"08:45","colStart":47,"subject":"","period":""},{"date":"2026-06-17","code":"ZI","time":"10:30","colStart":152,"subject":"","period":""},{"date":"2026-06-16","code":"ZI","time":"09:45","colStart":107,"subject":"","period":""},{"date":"2026-06-11","code":"BO","time":"08:25","colStart":27,"subject":"","period":"1e uur"},{"date":"2026-06-11","code":"BO","time":"09:10","colStart":72,"subject":"","period":"2e uur"},{"date":"2026-06-11","code":"ZI","time":"13:45","colStart":347,"subject":"","period":"7e uur"},{"date":"2026-06-09","code":"ZI","time":"09:55","colStart":117,"subject":"","period":"3e uur"},{"date":"2026-06-09","code":"ZI","time":"13:45","colStart":347,"subject":"","period":"7e uur"},{"date":"2026-06-08","code":"AO","time":"08:25","colStart":27,"subject":"","period":"1e uur"},{"date":"2026-06-08","code":"AO","time":"09:10","colStart":72,"subject":"","period":"2e uur"},{"date":"2026-06-08","code":"AO","time":"09:55","colStart":117,"subject":"","period":"3e uur"},{"date":"2026-06-05","code":"ZI","time":"11:00","colStart":182,"subject":"","period":"4e uur"},{"date":"2026-06-05","code":"ZI","time":"13:00","colStart":302,"subject":"","period":"6e uur"},{"date":"2026-06-04","code":"ZI","time":"08:25","colStart":27,"subject":"","period":"1e uur"},{"date":"2026-06-04","code":"ZI","time":"09:10","colStart":72,"subject":"","period":"2e uur"},{"date":"2026-06-02","code":"ZI","time":"08:25","colStart":27,"subject":"","period":"1e uur"},{"date":"2026-06-02","code":"ZI","time":"09:10","colStart":72,"subject":"","period":"2e uur"},{"date":"2026-06-02","code":"ZI","time":"11:00","colStart":182,"subject":"","period":"4e uur"},{"date":"2026-06-02","code":"ZI","time":"13:45","colStart":347,"subject":"","period":"7e uur"},{"date":"2026-06-01","code":"ZI","time":"08:25","colStart":27,"subject":"","period":"1e uur"},{"date":"2026-06-01","code":"ZI","time":"09:10","colStart":72,"subject":"","period":"2e uur"},{"date":"2026-06-01","code":"AO","time":"14:45","colStart":407,"subject":"","period":""}],"Julian Pas":[{"date":"2026-06-23","code":"ZI","time":"09:55","colStart":117,"subject":"fa - Blf - h4fa2","period":"7e uur"},{"date":"2026-06-23","code":"ZI","time":"11:00","colStart":182,"subject":"fa - Blf - h4fa2","period":"7e uur"},{"date":"2026-06-23","code":"ZI","time":"11:45","colStart":227,"subject":"fa - Blf - h4fa2","period":"7e uur"},{"date":"2026-06-23","code":"ZI","time":"13:00","colStart":302,"subject":"fa - Blf - h4fa2","period":"7e uur"},{"date":"2026-06-23","code":"ZI","time":"13:45","colStart":347,"subject":"fa - Blf - h4fa2","period":"7e uur"},{"date":"2026-06-23","code":"ZI","time":"15:30","colStart":452,"subject":"fa - Blf - h4fa2","period":"7e uur"},{"date":"2026-06-22","code":"ZI","time":"13:00","colStart":302,"subject":"","period":"6e uur"},{"date":"2026-06-12","code":"L","time":"14:45","colStart":407,"subject":"","period":""},{"date":"2026-06-11","code":"L","time":"11:00","colStart":182,"subject":"","period":"4e uur"},{"date":"2026-06-09","code":"AO","time":"15:30","colStart":452,"subject":"","period":""}],"Alexander Tak":[{"date":"2026-06-11","code":"SI","time":"08:25","colStart":27,"subject":"","period":"1e uur"},{"date":"2026-06-02","code":"L","time":"08:25","colStart":27,"subject":"","period":"1e uur"}]}');

// Color map
const C = {
  ZI:{bg:'#bfdbfe',fg:'#1d4ed8'},A:{bg:'#fecaca',fg:'#991b1b'},SP:{bg:'#fde68a',fg:'#92400e'},
  TA:{bg:'#e9d5ff',fg:'#6b21a8'},AO:{bg:'#a7f3d0',fg:'#065f46'},SI:{bg:'#bae6fd',fg:'#075985'},
  L:{bg:'#fbcfe8',fg:'#9d174d'},SC:{bg:'#fed7aa',fg:'#9a3412'},BV:{bg:'#bbf7d0',fg:'#14532d'},
  BO:{bg:'#f3e8ff',fg:'#581c87'},BR:{bg:'#e2e8f0',fg:'#334155'},SA:{bg:'#fecdd3',fg:'#881337'},
};
function chip(e) {
  const c = C[e.code]||{bg:'#e2e8f0',fg:'#334155'};
  const tip = [e.subject, e.period].filter(Boolean).join(' · ');
  const label = e.period ? e.period.replace(' uur','u') : e.time;
  return `<span class="chip" style="background:${c.bg};color:${c.fg}" title="${tip||e.time}">`
       + `<strong>${e.code}</strong> <span class="cl">${label}</span></span>`;
}

function getWeekKey(ds) {
  const d = new Date(ds+'T12:00:00');
  const day = d.getDay();
  const m = new Date(d); m.setDate(d.getDate() - day + (day===0?-6:1));
  return m.toISOString().split('T')[0];
}
const nlDay={0:'zo',1:'ma',2:'di',3:'wo',4:'do',5:'vr',6:'za'};
const nlMon=['','jan','feb','mrt','apr','mei','jun','jul','aug','sep','okt','nov','dec'];
function fmtD(ds){const d=new Date(ds+'T12:00:00');return `${nlDay[d.getDay()]} ${d.getDate()} ${nlMon[d.getMonth()+1]}`;}
function fmtW(wk){
  const m=new Date(wk+'T12:00:00'),f=new Date(m);f.setDate(m.getDate()+4);
  return `${m.getDate()}–${f.getDate()} ${nlMon[f.getMonth()+1]}`;
}

// Build week map
const weekMap={};
for(const[name,entries] of Object.entries(data)){
  for(const e of entries){
    const wk=getWeekKey(e.date);
    if(!weekMap[wk])weekMap[wk]={};
    if(!weekMap[wk][name])weekMap[wk][name]={};
    if(!weekMap[wk][name][e.date])weekMap[wk][name][e.date]=[];
    weekMap[wk][name][e.date].push(e);
  }
}
const weeks=Object.keys(weekMap).sort();

// Build student card HTML for one week
function studentCard(name, dateMap) {
  const dates = Object.keys(dateMap).sort().reverse(); // newest first
  const total = Object.values(dateMap).flat().length;
  
  // Count by code
  const counts={};
  Object.values(dateMap).flat().forEach(e=>{counts[e.code]=(counts[e.code]||0)+1;});
  const countStr = Object.entries(counts).map(([k,v])=>{
    const c=C[k]||{bg:'#e2e8f0',fg:'#475569'};
    return `<span style="background:${c.bg};color:${c.fg};padding:1px 5px;border-radius:8px;font-size:.68rem;font-weight:700">${k}×${v}</span>`;
  }).join(' ');

  let dayRows='';
  for(const date of dates){
    const entries=dateMap[date].sort((a,b)=>a.time.localeCompare(b.time));
    const chips=entries.map(chip).join('');
    dayRows+=`<div class="day-row"><span class="daylabel">${fmtD(date)}</span><span class="chips">${chips}</span></div>`;
  }

  return `<div class="card">
    <div class="card-hd">
      <span class="sname">${name}</span>
      <span class="stotal">${total}×</span>
    </div>
    <div class="card-counts">${countStr}</div>
    ${dayRows}
  </div>`;
}

let tabBtns='', tabDivs='';
weeks.forEach((wk,idx)=>{
  const active=idx===weeks.length-1;
  const label=fmtW(wk);
  tabBtns+=`<button class="tab${active?' active':''}" onclick="sw('${wk}')" id="b${wk}">${label}</button>`;

  const weekStudents=weekMap[wk];
  // Sort students by total absences desc
  const sorted=Object.entries(weekStudents).sort((a,b)=>Object.values(b[1]).flat().length-Object.values(a[1]).flat().length);
  const cards=sorted.map(([name,dm])=>studentCard(name,dm)).join('');
  const totalReg=Object.values(weekStudents).flatMap(dm=>Object.values(dm).flat()).length;
  const nStudents=Object.keys(weekStudents).length;

  tabDivs+=`<div class="tc${active?' active':''}" id="t${wk}">
    <div class="ws">${nStudents} leerling(en) · ${totalReg} registraties</div>
    <div class="grid">${cards}</div>
  </div>`;
});

// Legend
const legend=Object.entries(C).map(([code,c])=>
  `<span class="li" style="background:${c.bg};color:${c.fg}">${code}</span>`
).join('');

const html=`<!DOCTYPE html>
<html lang="nl">
<head>
<meta charset="UTF-8">
<title>Verzuimoverzicht H4C – Juni 2026</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;background:#f1f5f9;color:#1e293b;font-size:13px}
header{background:linear-gradient(135deg,#1e40af,#2563eb);color:white;padding:14px 20px;display:flex;align-items:center;justify-content:space-between}
header h1{font-size:1.1rem;font-weight:700}
header p{opacity:.75;font-size:.75rem;margin-top:2px}
.main{max-width:1300px;margin:0 auto;padding:16px}
/* Tabs */
.tabs{display:flex;gap:2px;flex-wrap:wrap;border-bottom:2px solid #cbd5e1;margin-bottom:14px}
.tab{padding:7px 16px;border:none;background:transparent;cursor:pointer;font-size:.8rem;color:#64748b;border-radius:5px 5px 0 0;border-bottom:2px solid transparent;margin-bottom:-2px;font-family:inherit;transition:all .12s}
.tab:hover{background:#e2e8f0;color:#1e293b}
.tab.active{color:#1d4ed8;border-bottom-color:#1d4ed8;font-weight:700;background:#dbeafe}
.tc{display:none}.tc.active{display:block}
.ws{font-size:.75rem;color:#64748b;margin-bottom:10px;padding:5px 10px;background:#e2e8f0;border-radius:5px;display:inline-block}
/* Cards grid */
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(340px,1fr));gap:10px}
.card{background:white;border-radius:8px;box-shadow:0 1px 3px rgba(0,0,0,.08);overflow:hidden;border:1px solid #e2e8f0}
.card-hd{display:flex;justify-content:space-between;align-items:center;padding:8px 12px;background:#f8fafc;border-bottom:1px solid #e2e8f0}
.sname{font-weight:700;font-size:.88rem;color:#1e293b}
.stotal{font-weight:800;font-size:.88rem;color:#64748b;background:#e2e8f0;padding:1px 7px;border-radius:10px}
.card-counts{padding:5px 12px 4px;display:flex;gap:4px;flex-wrap:wrap;border-bottom:1px solid #f1f5f9}
/* Day rows */
.day-row{display:flex;align-items:flex-start;gap:6px;padding:5px 12px;border-bottom:1px solid #f8fafc}
.day-row:last-child{border-bottom:none}
.daylabel{min-width:72px;font-size:.75rem;color:#64748b;font-weight:600;padding-top:3px;white-space:nowrap}
.chips{display:flex;flex-wrap:wrap;gap:4px}
.chip{display:inline-flex;align-items:center;gap:3px;padding:2px 7px;border-radius:12px;font-size:.72rem;cursor:default;white-space:nowrap}
.chip strong{font-weight:800;font-size:.7rem}
.cl{opacity:.85;font-size:.68rem}
/* Legend */
.leg{margin-top:14px;display:flex;flex-wrap:wrap;gap:5px;align-items:center}
.leg-label{font-size:.72rem;color:#64748b;font-weight:600}
.li{display:inline-block;padding:2px 8px;border-radius:9px;font-size:.7rem;font-weight:800}
@media(max-width:600px){.grid{grid-template-columns:1fr}}
@media print{.tabs{display:none}.tc{display:block!important}.grid{grid-template-columns:repeat(2,1fr)}}
</style>
</head>
<body>
<header>
  <div><h1>📋 Verzuimoverzicht H4C</h1><p>Juni 2026 · Mentoroverzicht · di 23 jun 2026</p></div>
  <div style="font-size:.75rem;opacity:.75;text-align:right">Hover op blokje<br>voor vakinfo</div>
</header>
<div class="main">
  <div class="tabs">${tabBtns}</div>
  ${tabDivs}
  <div class="leg"><span class="leg-label">Codes:</span>${legend}</div>
</div>
<script>
function sw(wk){
  document.querySelectorAll('.tab').forEach(b=>b.classList.remove('active'));
  document.querySelectorAll('.tc').forEach(c=>c.classList.remove('active'));
  document.getElementById('b'+wk).classList.add('active');
  document.getElementById('t'+wk).classList.add('active');
}
</script>
</body>
</html>`;

fs.writeFileSync('/sessions/beautiful-ecstatic-babbage/mnt/outputs/verzuim_H4C_juni2026.html', html);
console.log('Done! ' + html.length + ' chars');
