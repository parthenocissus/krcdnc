$(document).ready(function () {

    let toggle = true;

    let mainMenuWidth = "18%";
    // ista granica kao @media u svesvrstani-stilovi.css (ranije 650px, pa su ekrani 651-769 px dobijali
    // mobilni meni preko celog ekrana pomeren nadole za 3vw); proverava se pri svakom otvaranju,
    // da bi radilo i posle promene veličine prozora ili rotacije tableta
    let mobileQuery = "(max-width: 769px)";
    let mainMenuTop = () => window.matchMedia(mobileQuery).matches ? "0" : "3vw";

    let changeLine = (id, x1, y1, x2, y2) => {
        d3.select(id).transition()
            .ease(d3.easeCubicOut)
            .duration(200)
            .attr("x1", x1)
            .attr("y1", y1)
            .attr("x2", x2)
            .attr("y2", y2);
    }

    let changeLineOn = () => {
        changeLine("#hamburgerLine1", 1.3, 18.8, 18.8, 1.3);
        changeLine("#hamburgerLine2", 1.3, 1.3, 18.8, 18.8);
    }

    let changeLineOff = () => {
        changeLine("#hamburgerLine1", 0, 6.2, 20, 6.2);
        changeLine("#hamburgerLine2", 0, 13.8, 20, 13.8);
    }

    let menuOn = () => {
        changeLineOn();
        $("#gray-fog").stop(true, true).fadeIn();
        $("#vertical-menu").stop(true, true).hide();
        $("#main-menu").stop(true).animate({
            top: mainMenuTop()
        }, 400, () => {
            $("#vertical-menu").fadeIn(180);
        });
        toggle = false;
    }

    // let menuOnMobile = () => {
    //     changeLineOn();
    //     $("#main-menu").fadeIn(300, () => {
    //         $("#vertical-menu").fadeIn(180);
    //     });
    //     toggle = false;
    // }

    let menuOff = () => {
        changeLineOff();
        $("#main-menu").stop(true);
        $("#vertical-menu").stop(true, true).fadeOut(180, () => {
            $("#gray-fog").stop(true, true).fadeOut();
            $("#main-menu").stop(true).animate({
                top: "100vh"
            });
        });
        toggle = true;
    }

    // let menuOffMobile = () => {
    //     changeLineOff();
    //     $("#vertical-menu").fadeOut(180, () => {
    //         $("#main-menu").fadeOut(180);
    //     });
    //     toggle = true;
    // }

    d3.select(".menu").on("click", () => {
        (toggle) ? menuOn() : menuOff();
    });

    $("#gray-fog").on("click", () => {
        menuOff();
    });

    // Esc zatvara meni
    $(document).on("keydown", (e) => {
        if (e.key === "Escape" && !toggle) menuOff();
    });

    // promena veličine prozora dok je meni otvoren: vrati ga na pravo mesto
    $(window).on("resize", () => {
        if (!toggle) $("#main-menu").stop(true).css("top", mainMenuTop());
    });

});